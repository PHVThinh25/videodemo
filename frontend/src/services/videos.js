    import { api } from './client'
    export async function listVideos(){
      const { data } = await api.get('/videos')
      return data
    }
    