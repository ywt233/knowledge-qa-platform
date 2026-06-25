import { ref, type Ref } from 'vue'

interface Callbacks {
  onThinking?: (d: string) => void
  onRetrieval?: (d: any) => void
  onContent?: (d: string) => void
  onReferences?: (d: any[]) => void
  onUsage?: (d: any) => void
  onError?: (e: Error) => void
  onDone?: () => void
}

export function useSSE() {
  const isStreaming = ref(false)
  let ctrl: AbortController | null = null

  async function send(url: string, body: any, cb: Callbacks) {
    ctrl = new AbortController(); isStreaming.value = true
    try {
      const res = await fetch(url, {
        method: 'POST', headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${localStorage.getItem('token')}`, 'Accept': 'text/event-stream' },
        body: JSON.stringify(body), signal: ctrl.signal,
      })
      if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail || `HTTP ${res.status}`)
      const reader = res.body?.getReader(); if (!reader) throw new Error('不支持流式')
      const dec = new TextDecoder(); let buf = ''
      while (true) {
        const { done, value } = await reader.read(); if (done) break
        buf += dec.decode(value, { stream: true })
        for (const line of buf.split('\n')) {
          if (line.startsWith('data: ')) {
            const d = line.slice(6).trim(); if (d === '[DONE]') { cb.onDone?.(); continue }
            try {
              const p = JSON.parse(d)
              switch (p.type) {
                case 'thinking': cb.onThinking?.(p.data); break
                case 'retrieval': cb.onRetrieval?.(p.data); break
                case 'content': cb.onContent?.(p.data); break
                case 'references': cb.onReferences?.(p.data); break
                case 'usage': cb.onUsage?.(p.data); break
                case 'error': cb.onError?.(new Error(p.data.message)); break
              }
            } catch { cb.onContent?.(d) }
          }
        }
        buf = ''
      }
    } catch (e: any) { if (e.name !== 'AbortError') cb.onError?.(e) }
    finally { isStreaming.value = false; ctrl = null }
  }

  function stop() { ctrl?.abort(); isStreaming.value = false }
  return { isStreaming, send, stop }
}
