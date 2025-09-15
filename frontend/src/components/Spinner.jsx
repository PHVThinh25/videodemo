import React from "react";
export default function Spinner({ size = "md" }) {
  const dim = size === "lg" ? "w-10 h-10" : "w-6 h-6";
  return (
    <div
      className={`animate-spin rounded-full border-4 border-gray-200 border-t-gray-700 ${dim}`}
    />
  );
}
