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
  const [error, setError] = useState<string | null>(null);

  const refresh = async () => {
    setError(null);
    try {
      const response = await fetch(`${API_URL}/api/documents/`);
      if (!response.ok) {
        setError(`List failed: ${response.status} ${response.statusText}`);
        return;
      }
      setDocuments(await response.json());
    } catch (e) {
      setError(
        e instanceof Error
          ? `${e.message} — Is the Django backend running at ${API_URL}? (Try: backend → python manage.py runserver)`
          : "Network error — check API URL and backend.",
      );
    }
  };

  useEffect(() => {
    fetch(`${API_URL}/api/documents/`)
      .then((response) => {
        if (!response.ok) {
          throw new Error(`List failed: ${response.status}`);
        }
        return response.json();
      })
      .then((rows) => setDocuments(rows))
      .catch((e) =>
        setError(
          e instanceof Error
            ? `${e.message} — Is Django running at ${API_URL}?`
            : "Failed to load documents.",
        ),
      );
  }, []);

  const createDoc = async () => {
    setError(null);
    try {
      const response = await fetch(`${API_URL}/api/documents/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title, content, source_type: sourceType }),
      });
      if (!response.ok) {
        setError(`Save failed: ${response.status} ${response.statusText}`);
        return;
      }
      setTitle("");
      setContent("");
      await refresh();
    } catch (e) {
      setError(
        e instanceof Error
          ? `${e.message} — Is the Django backend running at ${API_URL}? (CORS is enabled in DEBUG.)`
          : "Failed to save — network error.",
      );
    }
  };

  const ingest = async (id: number) => {
    setError(null);
    try {
      const response = await fetch(`${API_URL}/api/documents/${id}/ingest/`, { method: "POST" });
      if (!response.ok) {
        setError(`Ingest failed: ${response.status}`);
        return;
      }
      await refresh();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Ingest failed.");
    }
  };

  return (
    <main className="mx-auto max-w-5xl p-6">
      <h1 className="mb-4 text-2xl font-bold">Document Admin</h1>
      {/* <p className="mb-2 text-sm text-gray-600">
        API: {API_URL} — set <code className="rounded bg-gray-100 px-1">NEXT_PUBLIC_API_URL</code> if needed.
      </p> */}
      {error ? (
        <div className="mb-4 rounded border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-800">{error}</div>
      ) : null}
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
