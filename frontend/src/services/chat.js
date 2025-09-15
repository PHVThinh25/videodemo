    import { api } from './client'
    export async function createSession(){
      const { data } = await api.post('/chat/session')
      return data
    }
    export async function sendMessage(payload){
      const { data } = await api.post('/chat/send', payload)
      return data
    }
    export async function history(sessionId){
      const { data } = await api.get(`/chat/history/${sessionId}`)
      return data
    }
    