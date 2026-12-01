
export interface Document {
  filename: string;
  total_pages: number;
  total_chunks: number;
}

export interface DocumentsResponse {
  total_documents: number;
  documents: Document[];
}

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export async function getDocuments(): Promise<DocumentsResponse> {
  const response = await fetch(`${API_BASE_URL}/api/documents`);

  if (!response.ok) {
    throw new Error("Failed to fetch documents");
  }

  return response.json();
}


export interface UploadResponse {
  message: string;
  filename: string;
  pages_processed: number;
  chunks_created: number;
  chunks_stored: number;
}

export async function uploadDocument(
  file: File
): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(
    `${API_BASE_URL}/api/documents/upload`,
    {
      method: "POST",
      body: formData,
    }
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(
      data.detail || "Failed to upload document"
    );
  }

  return data;
}


export async function deleteDocument(
  filename: string
): Promise<{ filename: string; deleted_chunks: number; message: string }> {
  const response = await fetch(
    `${API_BASE_URL}/api/documents/${encodeURIComponent(filename)}`,
    {
      method: "DELETE",
    }
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Failed to delete document");
  }

  return data;
}


export interface Citation {
  filename: string;
  page: number;
  chunk_index: number;
}

export interface ChatResponse {
  question: string;
  answer: string;
  sources: Citation[];
}


export async function askQuestion(
  question: string,
  filename?: string | null
): Promise<ChatResponse> {
  const response = await fetch(
    `${API_BASE_URL}/api/chat`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        question,
        filename: filename || null,
      }),
    }
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(
      data.detail || "Unable to process your question"
    );
  }

  return data;
}



export async function checkBackendHealth(): Promise<boolean> {
  try {
    const response = await fetch(
      `${API_BASE_URL}/health`,
      { cache: "no-store" }
    );

    if (!response.ok) {
      return false;
    }

    const data = await response.json();

    return data.status === "healthy";
  } catch (error) {
    console.error("Backend health check failed:", error);
    return false;
  }
}
