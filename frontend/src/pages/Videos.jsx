    import React, { useEffect, useState } from 'react'
    import { listVideos } from '../services/videos'

    export default function Videos(){
      const [items, setItems] = useState([])
      useEffect(()=>{
        listVideos().then(setItems).catch(()=>setItems([]))
      },[])
      return (
        <div>
          <h2 className="text-lg font-semibold mb-4">Videos</h2>
          <div className="grid md:grid-cols-3 gap-4">
            {items.map(v => (
              <div key={v.id} className="bg-white rounded-2xl shadow p-4">
                <div className="text-sm text-gray-500">{v.source} • {v.source_id}</div>
                <div className="font-semibold">{v.title || '(no title)'}</div>
                <a href={v.url} className="text-blue-600 hover:underline break-all" target="_blank" rel="noreferrer">{v.url}</a>
              </div>
            ))}
          </div>
        </div>
      )
    }
    