"use client";

import { useEffect, useState } from "react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

type DocumentRow = {
  id: number;
  title: string;
  source_type: string;
  processed: boolean;
  uploaded_at: string;
};

export default function AdminPage() {
  const [documents, setDocuments] = useState<DocumentRow[]>([]);
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");
  const [sourceType, setSourceType] = useState("other");

  const refresh = async () => {
    const response = await fetch(`${API_URL}/api/documents/`);
    setDocuments(await response.json());
  };

  useEffect(() => {
    fetch(`${API_URL}/api/documents/`)
      .then((response) => response.json())
      .then((rows) => setDocuments(rows))
      .catch(() => null);
  }, []);

  const createDoc = async () => {
    await fetch(`${API_URL}/api/documents/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title, content, source_type: sourceType }),
    });
    setTitle("");
    setContent("");
    await refresh();
  };

  const ingest = async (id: number) => {
    await fetch(`${API_URL}/api/documents/${id}/ingest/`, { method: "POST" });
    await refresh();
  };

  return (
    <main className="mx-auto max-w-5xl p-6">
      <h1 className="mb-4 text-2xl font-bold">Document Admin</h1>
      <div className="mb-6 rounded border p-4">
        <h2 className="mb-3 font-semibold">Create Document</h2>
        <div className="flex flex-col gap-2">
          <input className="rounded border px-3 py-2" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Title" />
          <textarea className="min-h-28 rounded border px-3 py-2" value={content} onChange={(e) => setContent(e.target.value)} placeholder="Document content" />
          <select className="rounded border px-3 py-2" value={sourceType} onChange={(e) => setSourceType(e.target.value)}>
            <option value="other">other</option>
            <option value="faq">faq</option>
            <option value="pricing">pricing</option>
            <option value="policy">policy</option>
            <option value="spec">spec</option>
          </select>
          <button onClick={createDoc} className="w-fit rounded bg-gray-900 px-4 py-2 text-white">Save</button>
        </div>
      </div>
      <div className="rounded border">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b text-left">
              <th className="p-2">Title</th>
              <th className="p-2">Type</th>
              <th className="p-2">Processed</th>
              <th className="p-2">Action</th>
            </tr>
          </thead>
          <tbody>
            {documents.map((doc) => (
              <tr key={doc.id} className="border-b">
                <td className="p-2">{doc.title}</td>
                <td className="p-2">{doc.source_type}</td>
                <td className="p-2">{doc.processed ? "yes" : "no"}</td>
                <td className="p-2">
                  <button onClick={() => ingest(doc.id)} className="rounded bg-blue-600 px-3 py-1 text-white">
                    Ingest
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </main>
  );
}
