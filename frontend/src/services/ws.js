    export function useWS(){
      // Dumb hook to show echo capability; will connect if VITE_WS_URL provided
      const url = import.meta.env.VITE_WS_URL
      if(!url) return null
      try{
        const ws = new WebSocket(url)
        ws.onopen = () => console.log('WS open')
        ws.onmessage = (evt) => console.log('WS message:', evt.data)
        ws.onerror = (e) => console.warn('WS error', e)
        ws.onclose = () => console.log('WS closed')
        return ws
      }catch(e){
        console.warn('WS init failed', e)
        return null
      }
    }
    