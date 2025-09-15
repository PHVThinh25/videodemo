    import { api, setAuthToken } from './client'

    export async function loginApi(email, password){
      const { data } = await api.post('/auth/login', { username: email, password })
      setAuthToken(data.access_token)
      return data
    }
    export async function meApi(){
      const { data } = await api.get('/users/me')
      return data
    }
    