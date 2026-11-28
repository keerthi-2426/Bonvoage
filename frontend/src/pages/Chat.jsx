import {
  useEffect,
  useRef,
  useState
} from "react";

import {
  sendMessage,
  getChatHistory
} from "../api";


function Chat() {

  const [messages, setMessages] =
    useState([]);

  const [question, setQuestion] =
    useState("");

  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState("");

  const bottomRef =
    useRef(null);


  useEffect(() => {

    loadHistory();

  }, []);


  useEffect(() => {

    bottomRef.current?.scrollIntoView({
      behavior: "smooth"
    });

  }, [messages]);


  async function loadHistory() {

    try {

      const history =
        await getChatHistory();

      const formatted =
        history.map(
          item => [
            {
              role: "user",
              text: item.question
            },

            {
              role: "assistant",
              text: item.answer,
              type: item.type,
              sources: []
            }
          ]
        ).flat();

      setMessages(
        formatted
      );

    } catch {

      // Ignore history loading errors.
    }
  }


  async function handleSubmit(e) {

    e.preventDefault();

    const text =
      question.trim();

    if (!text || loading) {

      return;
    }


    setError("");

    setQuestion("");


    setMessages(
      previous => [
        ...previous,

        {
          role: "user",
          text
        }
      ]
    );


    setLoading(true);


    try {

      const response =
        await sendMessage(
          text
        );


      setMessages(
        previous => [
          ...previous,

          {
            role: "assistant",
            text: response.answer,
            type: response.type,
            sources: response.sources
          }
        ]
      );

    } catch (err) {

      setError(
        err.message
      );

    } finally {

      setLoading(false);
    }
  }


  function badgeClass(type) {

    if (type === "DOCUMENT") {

      return "badge document-badge";
    }

    if (type === "HYBRID") {

      return "badge hybrid-badge";
    }

    return "badge general-badge";
  }


  return (

    <div className="chat-page">

      <div className="page-header">

        <span className="eyebrow">
          BONVOYAGE AI
        </span>

        <h1>
          Travel Assistant
        </h1>

        <p>
          Ask general travel questions or ask
          about your uploaded travel documents.
        </p>

      </div>


      <div className="chat-container">

        <div className="chat-messages">

          {messages.length === 0 && (

            <div className="chat-welcome">

              <div className="assistant-avatar">
                ✦
              </div>

              <h2>
                How can I help with your trip?
              </h2>

              <p>
                Try asking:
              </p>

              <div className="suggestion-list">

                <button
                  onClick={() =>
                    setQuestion(
                      "What is the best time to visit Japan?"
                    )
                  }
                >
                  What is the best time to visit Japan?
                </button>

                <button
                  onClick={() =>
                    setQuestion(
                      "What places should I visit in Italy?"
                    )
                  }
                >
                  What places should I visit in Italy?
                </button>

                <button
                  onClick={() =>
                    setQuestion(
                      "What is my flight number?"
                    )
                  }
                >
                  What is my flight number?
                </button>

              </div>

            </div>

          )}


          {messages.map(
            (message, index) => (

              <div
                className={
                  message.role === "user"
                    ? "chat-message user-message"
                    : "chat-message assistant-message"
                }
                key={index}
              >

                {message.role === "assistant" && (

                  <div className="assistant-avatar small">
                    ✦
                  </div>

                )}


                <div className="message-body">

                  <div className="message-text">

                    {message.text}

                  </div>


                  {message.type && (

                    <div className="message-meta">

                      <span
                        className={
                          badgeClass(
                            message.type
                          )
                        }
                      >
                        {message.type}
                      </span>


                      {message.type === "DOCUMENT" && (

                        <span>
                          Answered from uploaded documents
                        </span>

                      )}

                      {message.type === "GENERAL" && (

                        <span>
                          General travel knowledge
                        </span>

                      )}

                      {message.type === "HYBRID" && (

                        <span>
                          Documents + travel knowledge
                        </span>

                      )}

                    </div>

                  )}


                  {message.sources &&
                    message.sources.length > 0 && (

                    <div className="sources">

                      <strong>
                        Sources
                      </strong>

                      {message.sources.map(
                        (source, sourceIndex) => (

                          <span
                            key={sourceIndex}
                          >
                            📄 {source.filename}
                          </span>

                        )
                      )}

                    </div>

                  )}

                </div>

              </div>

            )
          )}


          {loading && (

            <div className="chat-message assistant-message">

              <div className="assistant-avatar small">
                ✦
              </div>

              <div className="typing">
                Bonvoyage is thinking...
              </div>

            </div>

          )}


          <div
            ref={bottomRef}
          />

        </div>


        {error && (

          <div className="error-message">
            {error}
          </div>

        )}


        <form
          className="chat-input-area"
          onSubmit={handleSubmit}
        >

          <input
            value={question}
            onChange={
              e =>
                setQuestion(
                  e.target.value
                )
            }
            placeholder="Ask anything about your journey..."
          />

          <button
            className="send-button"
            disabled={loading}
          >
            ➤
          </button>

        </form>

      </div>

    </div>
  );
}


export default Chat;