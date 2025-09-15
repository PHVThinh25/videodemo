import React, { useState } from 'react'
import { postFeed, postPhoto, postVideo } from '../services/facebook'

function Card({ title, children }){
  return <div className="bg-white rounded-2xl shadow p-4"><h3 className="font-semibold mb-3">{title}</h3>{children}</div>
}

export default function Facebook(){
  const [resp, setResp] = useState(null)

  const [pageId, setPageId] = useState('')
  const now = Math.ceil(Date.now()/1000)+600

  const handleFeed = async (e)=>{
    e.preventDefault()
    const form = new FormData(e.currentTarget)
    const payload = {
      page_id: form.get('page_id') || undefined,
      message: form.get('message') || '',
      link: form.get('link') || undefined,
      published: form.get('published') === 'on',
      scheduled_publish_time: form.get('scheduled_publish_time') ? parseInt(form.get('scheduled_publish_time')) : undefined
    }
    const r = await postFeed(payload); setResp(r)
  }
  const handlePhoto = async (e)=>{
    e.preventDefault()
    const form = new FormData(e.currentTarget)
    const payload = {
      page_id: form.get('page_id') || undefined,
      url: form.get('url') || '',
      caption: form.get('caption') || undefined,
      published: form.get('published') === 'on',
      scheduled_publish_time: form.get('scheduled_publish_time') ? parseInt(form.get('scheduled_publish_time')) : undefined
    }
    const r = await postPhoto(payload); setResp(r)
  }
  const handleVideo = async (e)=>{
    e.preventDefault()
    const form = new FormData(e.currentTarget)
    const payload = {
      page_id: form.get('page_id') || undefined,
      file_url: form.get('file_url') || '',
      title: form.get('title') || undefined,
      description: form.get('description') || undefined,
      published: form.get('published') === 'on',
      scheduled_publish_time: form.get('scheduled_publish_time') ? parseInt(form.get('scheduled_publish_time')) : undefined
    }
    const r = await postVideo(payload); setResp(r)
  }

  return (
    <div className="grid gap-4 md:grid-cols-3">
      <Card title="Feed (text/link)">
        <form onSubmit={handleFeed} className="space-y-2">
          <input name="page_id" value={pageId} onChange={e=>setPageId(e.target.value)} className="w-full border rounded px-3 py-2" placeholder="page_id (optional if backend has default)"/>
          <textarea name="message" className="w-full border rounded px-3 py-2" placeholder="message" />
          <input name="link" className="w-full border rounded px-3 py-2" placeholder="link (optional)" />
          <div className="flex items-center gap-2">
            <input type="checkbox" name="published" defaultChecked/>
            <label>published</label>
          </div>
          <input name="scheduled_publish_time" className="w-full border rounded px-3 py-2" placeholder={`scheduled_publish_time (unix) e.g. ${now}`} />
          <button className="px-3 py-2 rounded bg-gray-900 text-white">Post Feed</button>
        </form>
      </Card>
      <Card title="Photo (url)">
        <form onSubmit={handlePhoto} className="space-y-2">
          <input name="page_id" value={pageId} onChange={e=>setPageId(e.target.value)} className="w-full border rounded px-3 py-2" placeholder="page_id (optional)"/>
          <input name="url" className="w-full border rounded px-3 py-2" placeholder="image url" />
          <input name="caption" className="w-full border rounded px-3 py-2" placeholder="caption (optional)" />
          <div className="flex items-center gap-2">
            <input type="checkbox" name="published" defaultChecked/>
            <label>published</label>
          </div>
          <input name="scheduled_publish_time" className="w-full border rounded px-3 py-2" placeholder={`scheduled_publish_time (unix) e.g. ${now}`} />
          <button className="px-3 py-2 rounded bg-gray-900 text-white">Post Photo</button>
        </form>
      </Card>
      <Card title="Video (file_url)">
        <form onSubmit={handleVideo} className="space-y-2">
          <input name="page_id" value={pageId} onChange={e=>setPageId(e.target.value)} className="w-full border rounded px-3 py-2" placeholder="page_id (optional)"/>
          <input name="file_url" className="w-full border rounded px-3 py-2" placeholder="video file_url" />
          <input name="title" className="w-full border rounded px-3 py-2" placeholder="title (optional)" />
          <textarea name="description" className="w-full border rounded px-3 py-2" placeholder="description (optional)" />
          <div className="flex items-center gap-2">
            <input type="checkbox" name="published" defaultChecked/>
            <label>published</label>
          </div>
          <input name="scheduled_publish_time" className="w-full border rounded px-3 py-2" placeholder={`scheduled_publish_time (unix) e.g. ${now}`} />
          <button className="px-3 py-2 rounded bg-gray-900 text-white">Post Video</button>
        </form>
      </Card>

      {resp && <div className="md:col-span-3 bg-white rounded-2xl shadow p-4"><div className="text-sm text-gray-500">Response</div><pre className="text-xs">{JSON.stringify(resp, null, 2)}</pre></div>}
    </div>
  )
}
