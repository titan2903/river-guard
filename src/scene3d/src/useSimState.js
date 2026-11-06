import { useEffect, useState } from 'react'

// State dari backend lewat WebSocket (?ws=ws://localhost:8000/ws); tanpa itu, putar ulang file mock.
export function useSimState() {
  const [state, setState] = useState(null)
  const params = new URLSearchParams(location.search)
  const ws = params.get('ws')
  const mock = params.get('mock') ?? (params.get('demo') === 's11' ? 's11-tiga-air' : 's1-lonjakan-asam')

  useEffect(() => {
    if (ws) {
      const sock = new WebSocket(ws)
      sock.onmessage = (e) => setState(JSON.parse(e.data))
      return () => sock.close()
    }
    let i = 0, timer
    fetch(`${import.meta.env.BASE_URL}mock/${mock}.json`)
      .then((r) => r.json())
      .then((frames) => {
        setState(frames[0])
        timer = setInterval(() => setState(frames[++i % frames.length]), 1000)
      })
    return () => clearInterval(timer)
  }, [ws, mock])

  return { state, source: ws ? `WebSocket ${ws}` : `mock ${mock}` }
}
