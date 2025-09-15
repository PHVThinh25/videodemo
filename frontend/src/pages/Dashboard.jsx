import React from "react";
export default function Dashboard() {
  return (
    <div className="grid gap-4 md:grid-cols-3">
      <div className="bg-white rounded-2xl shadow p-4">Welcome to VSA</div>
      <div className="bg-white rounded-2xl shadow p-4">Stats (mock)</div>
      <div className="bg-white rounded-2xl shadow p-4">
        Recent activity (mock)
      </div>
    </div>
  );
}
