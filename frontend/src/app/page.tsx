"use client";

import { useEffect, useRef, useState } from "react";
import styles from "./page.module.css";

import {
  getDocuments,
  uploadDocument,
  deleteDocument,
  askQuestion,
  checkBackendHealth,
  type Document,
  type Citation,
} from "@/services/api";

interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources?: Citation[];
}

const suggestions = [
  {
    title: "Summarize a research paper",
    description: "Extract the key findings and conclusions from a document.",
    icon: "📄",
  },
  {
    title: "Compare multiple documents",
    description: "Identify similarities, differences and research gaps.",
    icon: "⚖️",
  },
  {
    title: "Explain a complex concept",
    description: "Get clear explanations grounded in your uploaded sources.",
    icon: "💡",
  },
  {
    title: "Find specific information",
    description:
      "Search across your research documents using natural language.",
    icon: "🔎",
  },
];

function formatFilename(filename: string): string {
  return filename.replace(/^[a-f0-9]{32}_/i, "");
}

export default function Home() {
  // Document library state
  const [documents, setDocuments] = useState<Document[]>([]);
  const [loadingDocuments, setLoadingDocuments] = useState(true);
  const [apiError, setApiError] = useState("");
  const [deletingFilename, setDeletingFilename] = useState("");
  const [deleteError, setDeleteError] = useState("");
  // Chat document scope
  const [selectedFilename, setSelectedFilename] = useState("");
  // Upload state
  const [uploading, setUploading] = useState(false);
  const [uploadMessage, setUploadMessage] = useState("");
  const [uploadError, setUploadError] = useState("");

  // Chat state
  const [messages, setMessages] = useState<Message[]>([]);
  const [question, setQuestion] = useState("");
  const [sending, setSending] = useState(false);
  const [chatError, setChatError] = useState("");

  // Backend connection state
  const [backendStatus, setBackendStatus] = useState<
    "checking" | "connected" | "disconnected"
  >("checking");

  // Used to scroll to the latest chat message
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Fetch documents when the page loads
  useEffect(() => {
    let isActive = true;

    async function loadDocuments() {
      try {
        const data = await getDocuments();

        if (isActive) {
          setDocuments(data.documents);
          setApiError("");
        }
      } catch (error) {
        console.error("Document loading failed:", error);

        if (isActive) {
          setApiError("Unable to connect to the backend");
        }
      } finally {
        if (isActive) {
          setLoadingDocuments(false);
        }
      }
    }

    loadDocuments();

    return () => {
      isActive = false;
    };
  }, []);

  // Check backend health every 15 seconds
  useEffect(() => {
    let isActive = true;

    async function checkConnection() {
      const isHealthy = await checkBackendHealth();

      if (isActive) {
        setBackendStatus(isHealthy ? "connected" : "disconnected");
      }
    }

    checkConnection();

    const intervalId = setInterval(checkConnection, 15000);

    return () => {
      isActive = false;
      clearInterval(intervalId);
    };
  }, []);

  // Automatically scroll when messages or loading state change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
      block: "end",
    });
  }, [messages, sending]);

  // Upload a PDF

  async function handleFileUpload(event: React.ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];

    if (!file) return;

    setUploadMessage("");
    setUploadError("");

    if (
      !file.name.toLowerCase().endsWith(".pdf") ||
      (file.type && file.type !== "application/pdf")
    ) {
      setUploadError("Please select a valid PDF file.");
      event.target.value = "";
      return;
    }

    try {
      setUploading(true);

      // Step 1: Upload and process the PDF.
      const result = await uploadDocument(file);

      // Step 2: Report successful ingestion immediately.
      setUploadMessage(
        `${formatFilename(result.filename)} uploaded successfully.`
      );

      // Step 3: Refresh the document library independently.
      try {
        const data = await getDocuments();

        setDocuments(data.documents);
        setApiError("");
      } catch (refreshError) {
        console.error("Document library refresh failed:", refreshError);

        setApiError(
          "Document uploaded successfully, but the library could not be refreshed. Please reload the page."
        );
      }
    } catch (error) {
      console.error("Upload failed:", error);

      const errorMessage =
        error instanceof TypeError
          ? "Unable to connect to the backend. Please check whether the server is running."
          : error instanceof Error
          ? error.message
          : "Unable to upload document.";

      // Handle duplicate PDF uploads.
      const duplicatePrefix = "This PDF has already been uploaded as:";

      if (errorMessage.startsWith(duplicatePrefix)) {
        const existingFilename = errorMessage
          .slice(duplicatePrefix.length)
          .trim();

        setUploadError(
          `This document already exists in your library as "${formatFilename(
            existingFilename
          )}". You can continue asking questions about it.`
        );
      } else if (errorMessage.toLowerCase().includes("only pdf")) {
        setUploadError("Only PDF files are supported.");
      } else if (errorMessage.toLowerCase().includes("invalid pdf")) {
        setUploadError("The selected file is not a valid PDF.");
      } else {
        setUploadError(errorMessage);
      }
    } finally {
      setUploading(false);

      // Allow selecting the same file again.
      event.target.value = "";
    }
  }

  async function handleDeleteDocument(document: Document) {
    const displayName = formatFilename(document.filename);

    const confirmed = window.confirm(
      `Are you sure you want to delete "${displayName}"?\n\n` +
        `This will permanently remove the PDF and its indexed content.`
    );

    if (!confirmed || deletingFilename) return;

    setDeletingFilename(document.filename);
    setDeleteError("");
    setUploadMessage("");

    try {
      const result = await deleteDocument(document.filename);

      // Reset scope immediately after confirmed backend deletion.
      setSelectedFilename((current) =>
        current === document.filename ? "" : current
      );

      setUploadMessage(
        `${displayName} deleted successfully. ${result.deleted_chunks} chunks removed.`
      );

      // Refresh the library separately.
      try {
        const data = await getDocuments();
        setDocuments(data.documents);
        setApiError("");
      } catch (refreshError) {
        console.error("Library refresh failed:", refreshError);
        setApiError(
          "Document deleted successfully, but the library could not refresh. Please reload the page."
        );
      }
    } catch (error) {
      console.error("Document deletion failed:", error);

      setDeleteError(
        error instanceof Error
          ? error.message
          : "Unable to delete document. Please try again."
      );
    } finally {
      setDeletingFilename("");
    }
  }

  // Send a question to the RAG backend
  async function handleSendMessage() {
    const trimmedQuestion = question.trim();

    if (!trimmedQuestion || sending) return;

    const userMessage: Message = {
      id: crypto.randomUUID(),
      role: "user",
      content: trimmedQuestion,
    };

    setMessages((previous) => [...previous, userMessage]);
    setQuestion("");
    setSending(true);
    setChatError("");

    try {
      const response = await askQuestion(
        trimmedQuestion,
        selectedFilename || null
      );

      const assistantMessage: Message = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: response.answer,
        sources: response.sources,
      };

      setMessages((previous) => [...previous, assistantMessage]);
    } catch (error) {
      console.error("Chat request failed:", error);

      setChatError(
        error instanceof Error
          ? error.message
          : "Unable to get an answer. Please try again."
      );
    } finally {
      setSending(false);
    }
  }

  // Clear conversation history
  function handleClearConversation() {
    if (sending) return;

    setMessages([]);
    setChatError("");
    setQuestion("");
  }

  return (
    <main className={styles.app}>
      <aside className={styles.sidebar}>
        <div className={styles.brand}>
          <div className={styles.brandIcon}>R</div>

          <div>
            <h1>ResearchMate</h1>
            <span>AI Research Assistant</span>
          </div>
        </div>

        <div className={styles.sidebarNavigation}>
          <p className={styles.sectionLabel}>WORKSPACE</p>

          <div className={`${styles.navItem} ${styles.activeNav}`}>
            <span>✦</span>
            <span>Research Chat</span>
          </div>

          <div className={styles.navItem}>
            <span>▤</span>
            <span>My Documents</span>
          </div>
        </div>

        <div className={styles.documentSection}>
          <div className={styles.documentHeading}>
            <p className={styles.sectionLabel}>YOUR LIBRARY</p>

            <span className={styles.documentCount}>
              {loadingDocuments ? "..." : documents.length}
            </span>
          </div>

          <label
            htmlFor="pdf-upload"
            className={`${styles.uploadButton} ${
              uploading ? styles.uploadDisabled : ""
            }`}
          >
            <span>{uploading ? "↻" : "+"}</span>
            {uploading ? "Uploading..." : "Upload PDF"}
          </label>

          <input
            id="pdf-upload"
            type="file"
            accept=".pdf,application/pdf"
            onChange={handleFileUpload}
            disabled={uploading}
            className={styles.fileInput}
          />

          {uploadMessage && (
            <p
              className={styles.uploadSuccess}
              role="status"
              aria-live="polite"
            >
              {uploadMessage}
            </p>
          )}

          {uploadError && (
            <p className={styles.uploadError} role="alert">
              {uploadError}
            </p>
          )}

          {deleteError && (
            <p className={styles.uploadError} role="alert">
              {deleteError}
            </p>
          )}

          {loadingDocuments ? (
            <p className={styles.libraryMessage}>Loading documents...</p>
          ) : apiError ? (
            <p className={styles.errorMessage}>{apiError}</p>
          ) : documents.length === 0 ? (
            <div className={styles.emptyLibrary}>
              <span className={styles.libraryIcon}>▱</span>
              <p>No documents uploaded yet.</p>
              <span>Upload a PDF to start researching.</span>
            </div>
          ) : (
            <div className={styles.documentList}>
              {documents.map((document) => (
                <div className={styles.documentItem} key={document.filename}>
                  <span className={styles.pdfIcon}>PDF</span>

                  <div className={styles.documentInfo}>
                    <p title={document.filename}>
                      {formatFilename(document.filename)}
                    </p>

                    <span>
                      {document.total_pages} pages · {document.total_chunks}{" "}
                      chunks
                    </span>
                  </div>

                  <button
                    type="button"
                    onClick={() => handleDeleteDocument(document)}
                    disabled={Boolean(deletingFilename)}
                    title={`Delete ${formatFilename(document.filename)}`}
                    aria-label={`Delete ${formatFilename(document.filename)}`}
                    style={{
                      border: "none",
                      background: "transparent",
                      color: "#ef7777",
                      cursor: deletingFilename ? "not-allowed" : "pointer",
                      opacity: deletingFilename ? 0.4 : 1,
                      padding: "8px",
                      fontSize: "16px",
                      flexShrink: 0,
                    }}
                  >
                    {deletingFilename === document.filename ? "…" : "×"}
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className={styles.sidebarFooter}>
          <div className={styles.avatar}>RM</div>

          <div className={styles.profile}>
            <strong>Research Workspace</strong>
            <span>Personal workspace</span>
          </div>

          <span className={styles.footerDots}>•••</span>
        </div>
      </aside>

      <section className={styles.mainPanel}>
        <header className={styles.header}>
          <div>
            <p className={styles.breadcrumb}>WORKSPACE / RESEARCH CHAT</p>
            <h2>Research Chat</h2>
          </div>

          <div className={styles.headerRight}>
            {messages.length > 0 && (
              <button
                type="button"
                onClick={handleClearConversation}
                disabled={sending}
                style={{
                  padding: "7px 11px",
                  border: "1px solid #303847",
                  borderRadius: "7px",
                  background: "transparent",
                  color: "#aebbd2",
                  fontSize: "11px",
                  cursor: sending ? "not-allowed" : "pointer",
                  opacity: sending ? 0.5 : 1,
                  marginRight: "14px",
                }}
              >
                Clear chat
              </button>
            )}

            <span
              className={`${styles.connectionIndicator} ${styles[backendStatus]}`}
            />

            <span>
              {backendStatus === "checking"
                ? "Checking backend..."
                : backendStatus === "connected"
                ? "Backend connected"
                : "Backend disconnected"}
            </span>
          </div>
        </header>

        <div className={styles.chatArea}>
          {messages.length === 0 ? (
            <div className={styles.welcome}>
              <div className={styles.welcomeIcon}>✦</div>

              <p className={styles.eyebrow}>YOUR AI RESEARCH COMPANION</p>

              <h1>
                Research smarter.
                <br />
                <span>Discover more.</span>
              </h1>

              <p className={styles.welcomeDescription}>
                Explore your research papers, understand complex ideas and
                discover insights across your documents with AI-powered question
                answering.
              </p>

              <div className={styles.suggestionGrid}>
                {suggestions.map((suggestion) => (
                  <article
                    className={styles.suggestionCard}
                    key={suggestion.title}
                  >
                    <span className={styles.suggestionIcon}>
                      {suggestion.icon}
                    </span>

                    <h3>{suggestion.title}</h3>
                    <p>{suggestion.description}</p>
                  </article>
                ))}
              </div>
            </div>
          ) : (
            <div className={styles.messageList}>
              {messages.map((message) => {
                // Remove duplicate citations for the same document page
                const uniqueSources = message.sources
                  ? Array.from(
                      new Map(
                        message.sources.map((source) => [
                          `${source.filename}-${source.page}`,
                          source,
                        ])
                      ).values()
                    )
                  : [];

                return (
                  <article
                    key={message.id}
                    className={`${styles.message} ${
                      message.role === "user"
                        ? styles.userMessage
                        : styles.assistantMessage
                    }`}
                  >
                    <div className={styles.messageAvatar}>
                      {message.role === "user" ? "You" : "R"}
                    </div>

                    <div className={styles.messageContent}>
                      <p className={styles.messageRole}>
                        {message.role === "user" ? "You" : "ResearchMate AI"}
                      </p>

                      <div className={styles.messageText}>
                        {message.content}
                      </div>

                      {uniqueSources.length > 0 && (
                        <div className={styles.citationList}>
                          <p>Sources</p>

                          {uniqueSources.map((source) => (
                            <span
                              key={`${source.filename}-${source.page}`}
                              className={styles.citation}
                              title={`${source.filename}, page ${source.page}, chunk ${source.chunk_index}`}
                            >
                              {formatFilename(source.filename)} · Page{" "}
                              {source.page}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  </article>
                );
              })}

              {sending && (
                <div className={styles.loadingMessage}>
                  <span className={styles.loadingDot} />
                  ResearchMate is analyzing your documents...
                </div>
              )}

              {chatError && (
                <div aria-live="polite">
                  <p className={styles.chatError}>{chatError}</p>
                </div>
              )}

              <div ref={messagesEndRef} />
            </div>
          )}
        </div>

        <footer className={styles.composerArea}>
          <div className={styles.composer}>
            <div className={styles.documentSelector}>
              <label htmlFor="document-scope">Search in</label>

              <select
                id="document-scope"
                value={selectedFilename}
                onChange={(event) => setSelectedFilename(event.target.value)}
                disabled={sending || loadingDocuments || documents.length === 0}
              >
                <option value="">All documents</option>

                {documents.map((document) => (
                  <option key={document.filename} value={document.filename}>
                    {formatFilename(document.filename)}
                  </option>
                ))}
              </select>
            </div>
            <textarea
              className={styles.questionInput}
              placeholder="Ask a question about your research..."
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter" && !event.shiftKey) {
                  event.preventDefault();
                  handleSendMessage();
                }
              }}
              disabled={sending}
              rows={2}
            />

            <div className={styles.composerFooter}>
              <span>Answers are generated using your uploaded documents.</span>

              <button
                className={styles.sendButton}
                onClick={handleSendMessage}
                disabled={!question.trim() || sending}
                aria-label="Send question"
                type="button"
              >
                {sending ? "..." : "↑"}
              </button>
            </div>
          </div>

          <p className={styles.disclaimer}>
            ResearchMate AI can make mistakes. Verify important information
            against the cited sources.
          </p>
        </footer>
      </section>
    </main>
  );
}
