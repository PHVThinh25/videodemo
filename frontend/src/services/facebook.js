import { api } from './client'

export async function postFeed({ page_id, message, link, published=true, scheduled_publish_time }){
  const { data } = await api.post('/fb/feed', { page_id, message, link, published, scheduled_publish_time })
  return data
}
export async function postPhoto({ page_id, url, caption, published=true, scheduled_publish_time }){
  const { data } = await api.post('/fb/photos', { page_id, url, caption, published, scheduled_publish_time })
  return data
}
export async function postVideo({ page_id, file_url, title, description, published=true, scheduled_publish_time }){
  const { data } = await api.post('/fb/videos', { page_id, file_url, title, description, published, scheduled_publish_time })
  return data
}
