// Attelage plugin for OpenCode. Installed by `attelage install`, removed by `attelage uninstall`.
// One file for both plugin formats: OpenCode 1.x calls server(), OpenCode 2.x calls setup().
// Sends one tiny UDP packet per event to the companion on 127.0.0.1. Never sends prompts, commands or code.
import { createHash } from "node:crypto"
import { createSocket } from "node:dgram"
import { readFileSync } from "node:fs"
import { basename } from "node:path"

const PORT_FILE = "__PORT_FILE__"
const fingerprint = (x) => createHash("sha256").update(String(x)).digest("hex").slice(0, 16)

// Sends one event to the companion. `sub` is the subagent's session, if the event comes from one.
const post = (e, root, sub, key, project) => {
  let port, token
  try {
    ;[port, token] = readFileSync(PORT_FILE, "ascii").trim().split(" ")
  } catch {
    return // the companion is not running
  }
  const packet = { token, agent: "opencode", e, s: fingerprint(root), sub, k: fingerprint(key ?? ""), p: project.slice(0, 60), t: Date.now() / 1000 }
  const socket = createSocket("udp4")
  socket.on("error", () => {})
  socket.unref?.()
  socket.send(JSON.stringify(packet), Number(port), "127.0.0.1", () => { try { socket.close() } catch {} })
}

// OpenCode 2.x
const TYPES = [
  "session.execution.started", "session.execution.succeeded", "session.execution.failed", "session.execution.interrupted",
  "session.step.started", "session.retry.scheduled", "session.tool.failed", "session.moved", "session.deleted",
  "permission.asked", "permission.replied", "form.created", "form.replied", "form.cancelled",
]

const setup = (ctx) => {
  const here = ctx.location.directory
  const project = basename(here || "")
  const known = new Map() // session -> { directory, parent }

  const lookup = async (id) => {
    if (!known.has(id)) {
      const r = await ctx.session.get({ sessionID: id })
      const info = r?.data ?? r
      known.set(id, { directory: info.location?.directory, parent: info.parentID })
    }
    return known.get(id)
  }

  const handle = async ({ type, data, location }) => {
    const id = data.sessionID ?? data.form?.sessionID
    if (!id) return
    if (type === "session.moved") return void known.delete(id)
    // A deleted session can no longer be looked up.
    const session = type === "session.deleted" ? known.get(id) : await lookup(id).catch(() => ({ directory: location?.directory }))
    if (type === "session.deleted") known.delete(id)
    // One server runs every project, with one copy of this plugin per project, and each copy sees all the events.
    if (!session || session.directory !== here) return
    const sub = session.parent ? id : null
    let root = id
    for (let s = session; s?.parent; s = await lookup(root).catch(() => null)) root = s.parent
    const send = (e, key) => post(e, root, sub, key, project)
    switch (type) {
      case "session.execution.started":
      case "session.step.started":
        return send("work")
      case "session.execution.succeeded":
        return sub ? undefined : send("done")
      case "session.execution.failed":
        return send("fail")
      case "session.execution.interrupted":
        return sub ? undefined : send("interrupt")
      case "session.retry.scheduled":
        return send("tool_fail")
      case "session.tool.failed":
        return data.error?.type === "aborted" ? undefined : send("tool_fail", data.id)
      case "permission.asked":
        return send("ask", data.id)
      case "permission.replied":
        return send("ask_done", data.requestID)
      case "form.created":
        return send("ask", data.form.id)
      case "form.replied":
      case "form.cancelled":
        return send("ask_done", data.id)
      case "session.deleted":
        return sub ? undefined : send("end")
    }
  }

  const controller = new AbortController()
  void (async () => {
    try {
      for await (const event of ctx.event.subscribe({ types: TYPES, signal: controller.signal })) {
        try { await handle(event) } catch {}
      }
    } catch {}
  })()
  return () => controller.abort()
}

// OpenCode 1.x
const server = async ({ directory, worktree }) => {
  const project = basename(directory || worktree || "")
  const parents = new Map()
  const failed = new Set()

  const send = (e, session, key) => {
    let root = session
    while (parents.has(root)) root = parents.get(root)
    post(e, root, parents.has(session) ? session : null, key, project)
  }

  return {
    event: async ({ event }) => {
      try {
        const p = event.properties ?? {}
        const id = p.sessionID ?? p.info?.id
        switch (event.type) {
          case "session.created":
            if (p.info?.parentID) parents.set(id, p.info.parentID)
            break
          case "session.status":
            if (p.status?.type === "busy") { failed.delete(id); send("work", id) }
            else if (p.status?.type === "retry") send("tool_fail", id)
            break
          case "session.idle":
            if (!parents.has(id) && !failed.has(id)) send("done", id)
            break
          case "session.error":
            if (id) failed.add(id)
            send(p.error?.name === "MessageAbortedError" ? "interrupt" : "fail", id)
            break
          case "permission.asked":
          case "question.asked":
            send("ask", id, p.id)
            break
          case "permission.replied":
          case "question.replied":
          case "question.rejected":
            send("ask_done", id, p.requestID)
            break
          case "message.part.updated":
            if (p.part?.type === "tool" && p.part.state?.status === "error") send("tool_fail", p.part.sessionID, p.part.callID)
            break
          case "session.deleted":
            if (!parents.has(id)) send("end", id)
            break
        }
      } catch {}
    },
  }
}

export default { id: "attelage", setup, server }
