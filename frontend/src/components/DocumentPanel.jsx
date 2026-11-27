import { useEffect, useState } from "react";
import { getDocuments, uploadDocuments } from "../api";

export default function DocumentPanel() {
  const [documents, setDocuments] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    getDocuments().then(setDocuments).catch((e) => setError(e.message));
  }, []);

  async function handleFiles(event) {
    const files = [...event.target.files];
    event.target.value = "";
    if (files.length === 0) return;

    setUploading(true);
    setError("");
    try {
      await uploadDocuments(files);
      setDocuments(await getDocuments());
    } catch (e) {
      setError(e.message);
    } finally {
      setUploading(false);
    }
  }

  return (
    <aside className="panel">
      <h1>Document Chat</h1>
      <label className={`upload-button ${uploading ? "disabled" : ""}`}>
        {uploading ? "Processing documents..." : "Upload PDF or DOCX"}
        <input type="file" accept=".pdf,.docx" multiple hidden disabled={uploading} onChange={handleFiles} />
      </label>
      {error && <p className="error">{error}</p>}
      <h2>Documents</h2>
      {documents.length === 0 ? (
        <p className="muted">No documents uploaded yet.</p>
      ) : (
        <ul className="documents">
          {documents.map((name) => <li key={name}>{name}</li>)}
        </ul>
      )}
    </aside>
  );
}