import React from "react";
import AppRoutes from "./routes";
import Navbar from "./components/Navbar";

export default function App() {
  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <main className="container mx-auto p-4 flex-1">
        <AppRoutes />
      </main>
    </div>
  );
}
