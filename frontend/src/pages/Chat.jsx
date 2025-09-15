import React, { useEffect, useRef, useState } from "react";
import { createSession, sendMessage, history } from "../services/chat";
import { useWS } from "../services/ws";

export default function Chat() {
  const [sessionId, setSessionId] = useState(null);
  const [messages, setMessages] = useState([]);
  const inputRef = useRef();

  useEffect(() => {
    (async () => {
      const { id } = await createSession();
      setSessionId(id);
      const h = await history(id);
      setMessages(h);
    })();
  }, []);

  const onSend = async () => {
    const content = inputRef.current.value;
    if (!content || !sessionId) return;
    const res = await sendMessage({
      chat_session_id: sessionId,
      sender_type: "user",
      content,
    });
    setMessages((m) => [
      ...m,
      { sender_type: "user", content },
      { sender_type: "bot", content: res.reply },
    ]);
    inputRef.current.value = "";
  };

  // Optional: WebSocket echo (if VITE_WS_URL configured)
  const ws = useWS();

  return (
    <div className="max-w-2xl mx-auto">
      <div className="bg-white rounded-2xl shadow p-4 h-[60vh] overflow-auto">
        {messages.map((m, i) => (
          <div
            key={i}
            className={m.sender_type === "user" ? "text-right" : "text-left"}
          >
            <div
              className={
                "inline-block px-3 py-2 my-1 rounded-2xl " +
                (m.sender_type === "user"
                  ? "bg-gray-900 text-white"
                  : "bg-gray-100")
              }
            >
              {m.content}
            </div>
          </div>
        ))}
      </div>
      <div className="mt-3 flex gap-2">
        <input
          ref={inputRef}
          className="flex-1 border rounded px-3 py-2"
          placeholder="Type a message..."
        />
        <button
          onClick={onSend}
          className="px-4 py-2 rounded bg-gray-900 text-white"
        >
          Send
        </button>
      </div>
    </div>
  );
}
