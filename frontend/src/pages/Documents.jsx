import {
  useEffect,
  useState
} from "react";

import {
  uploadDocument,
  getDocuments,
  deleteDocument
} from "../api";


function Documents() {

  const [documents, setDocuments] =
    useState([]);

  const [selectedFile, setSelectedFile] =
    useState(null);

  const [loading, setLoading] =
    useState(false);

  const [message, setMessage] =
    useState("");

  const [error, setError] =
    useState("");


  async function loadDocuments() {

    try {

      const data =
        await getDocuments();

      setDocuments(data);

    } catch (err) {

      setError(
        err.message
      );
    }
  }


  useEffect(() => {

    loadDocuments();

  }, []);


  async function handleUpload() {

    if (!selectedFile) {

      setError(
        "Please select a file first."
      );

      return;
    }

    setError("");

    setMessage("");

    setLoading(true);

    try {

      const result =
        await uploadDocument(
          selectedFile
        );

      setMessage(
        result.message
      );

      setSelectedFile(null);

      document.getElementById(
        "document-file"
      ).value = "";

      await loadDocuments();

    } catch (err) {

      setError(
        err.message
      );

    } finally {

      setLoading(false);
    }
  }


  async function handleDelete(id) {

    const confirmed =
      window.confirm(
        "Delete this document?"
      );

    if (!confirmed) {
      return;
    }

    try {

      await deleteDocument(id);

      await loadDocuments();

    } catch (err) {

      setError(
        err.message
      );
    }
  }


  function formatSize(bytes) {

    if (bytes < 1024) {

      return `${bytes} B`;
    }

    if (bytes < 1024 * 1024) {

      return `${(
        bytes / 1024
      ).toFixed(1)} KB`;
    }

    return `${(
      bytes / (1024 * 1024)
    ).toFixed(1)} MB`;
  }


  return (

    <div className="page">

      <div className="page-header">

        <span className="eyebrow">
          PERSONAL DOCUMENTS
        </span>

        <h1>
          Your travel documents
        </h1>

        <p>
          Upload tickets, itineraries and
          booking documents to ask Bonvoyage
          questions about them.
        </p>

      </div>


      <div className="upload-card">

        <div className="upload-icon">
          ↑
        </div>

        <h2>
          Upload a travel document
        </h2>

        <p>
          PDF, TXT, Markdown, CSV and JSON files
          are supported.
        </p>


        <input
          id="document-file"
          type="file"
          accept=".pdf,.txt,.md,.csv,.json"
          onChange={
            e =>
              setSelectedFile(
                e.target.files?.[0] || null
              )
          }
        />


        {selectedFile && (

          <div className="selected-file">

            <span>
              📄
            </span>

            <strong>
              {selectedFile.name}
            </strong>

          </div>

        )}


        <button
          className="primary-button"
          onClick={handleUpload}
          disabled={loading}
        >

          {loading
            ? "Uploading..."
            : "Upload Document"
          }

        </button>

      </div>


      {message && (

        <div className="success-message">
          {message}
        </div>

      )}


      {error && (

        <div className="error-message">
          {error}
        </div>

      )}


      <section className="documents-section">

        <div className="section-title">

          <h2>
            Uploaded documents
          </h2>

          <span>
            {documents.length} document
            {documents.length !== 1
              ? "s"
              : ""
            }
          </span>

        </div>


        {documents.length === 0 ? (

          <div className="empty-state">

            <div>
              📄
            </div>

            <h3>
              No documents yet
            </h3>

            <p>
              Upload your first travel document
              to use document-based questions.
            </p>

          </div>

        ) : (

          <div className="document-list">

            {documents.map(
              document => (

                <div
                  className="document-item"
                  key={document.id}
                >

                  <div className="document-file-icon">
                    📄
                  </div>

                  <div className="document-details">

                    <h3>
                      {document.filename}
                    </h3>

                    <p>
                      {document.file_type}
                      {" · "}
                      {formatSize(
                        document.size
                      )}
                      {" · "}
                      {document.chunks}
                      {" chunks"}
                    </p>

                  </div>


                  <button
                    className="delete-button"
                    onClick={() =>
                      handleDelete(
                        document.id
                      )
                    }
                  >
                    Delete
                  </button>

                </div>

              )
            )}

          </div>

        )}

      </section>

    </div>
  );
}


export default Documents;