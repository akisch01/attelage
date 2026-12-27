// Attelage plugin for OpenCode. Installed by `attelage install`, removed by `attelage uninstall`.
// Sends one tiny UDP packet per event to the companion on 127.0.0.1. Never sends prompts, commands or code.
import { createHash } from "node:crypto"
import { createSocket } from "node:dgram"
import { readFileSync } from "node:fs"
import { basename } from "node:path"

const PORT_FILE = "__PORT_FILE__"
const fingerprint = (x) => createHash("sha256").update(String(x)).digest("hex").slice(0, 16)

export const Attelage = async ({ directory, worktree }) => {
  const project = basename(directory || worktree || "")
  const parents = new Map()
  const failed = new Set()

  const send = (e, session, key) => {
    let port, token
    try {
      ;[port, token] = readFileSync(PORT_FILE, "ascii").trim().split(" ")
    } catch {
      return // the companion is not running
    }
    const sub = parents.has(session) ? session : null
    let root = session
    while (parents.has(root)) root = parents.get(root)
    const packet = { token, agent: "opencode", e, s: fingerprint(root), sub, k: fingerprint(key ?? ""), p: project.slice(0, 60), t: Date.now() / 1000 }
    const socket = createSocket("udp4")
    socket.on("error", () => {})
    socket.unref?.()
    socket.send(JSON.stringify(packet), Number(port), "127.0.0.1", () => { try { socket.close() } catch {} })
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
