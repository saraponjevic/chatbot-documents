async function request(path, options) {
  const response = await fetch(`/api${path}`, options);
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    throw new Error(typeof data?.detail === "string" ? data.detail : "Something went wrong. Please try again.");
  }
  return data;
}

export function getDocuments() {
  return request("/documents");
}

export function uploadDocuments(files) {
  const form = new FormData();
  for (const file of files) {
    form.append("files", file);
  }
  return request("/documents", { method: "POST", body: form });
}


export function askQuestion(question) {
  return request("/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
}