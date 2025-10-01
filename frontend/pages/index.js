import { useState, useRef, useEffect } from "react";
import axios from "axios";
import { ArrowPathIcon, HandThumbUpIcon, HandThumbDownIcon } from "@heroicons/react/24/outline";
import Table from "../components/Table";

export default function Chatbot() {
  const [messages, setMessages] = useState([
    {
      sender: "bot",
      name: "POS Pal",
      text: `Hello! I'm POS Pal, your AI assistant. Ask about your data! (Beta)`,
      timestamp: new Date().toISOString(),
    },
  ]);
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  // Auto-scroll to bottom
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleAsk = async () => {
    if (!question.trim()) return;

    const userMsg = { sender: "user", text: question, timestamp: new Date().toISOString() };
    setMessages((prev) => [...prev, userMsg]);
    setQuestion("");
    setLoading(true);

    try {
      const res = await axios.get("http://localhost:8000/ask", {
        params: { question },
      });
      console.log("API Response:", res.data); // Debug

      const botMsg = {
        sender: "bot",
        name: "POS Pal",
        text: res.data.human || "Here are the results:",
        sql: res.data.sql,
        results: res.data.results?.rows, // Use results.rows
        timestamp: new Date().toISOString(),
      };

      setMessages((prev) => [...prev, botMsg]);
    } catch (err) {
      console.error("API Error:", err);
      setMessages((prev) => [
        ...prev,
        {
          sender: "bot",
          name: "POS Pal",
          text: "❌ Sorry, I couldn't fetch the response. Please try again.",
          timestamp: new Date().toISOString(),
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setQuestion("");
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-200 flex items-center justify-center p-4">
      {/* Chat Window */}
      <div className="w-full max-w-sm h-[400px] bg-white shadow-lg rounded-xl flex flex-col border border-gray-200">
        {/* Header */}
        <div className="p-3 bg-blue-600 text-white rounded-t-xl flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-6 h-6 rounded-full bg-white/20 flex items-center justify-center">
              <span className="text-xs font-bold">POS</span>
            </div>
            <span className="text-sm font-semibold">POS Pal</span>
          </div>
          <span className="text-xs opacity-75">Beta</span>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-3 space-y-3 bg-gray-50">
          {console.log("Messages:", messages)} {/* Debug */}
          {messages.map((msg, idx) => (
            <div
              key={idx}
              className={`flex flex-col ${
                msg.sender === "user" ? "items-end" : "items-start"
              } animate-slide-in`}
            >
              {/* Sender Name and Timestamp */}
              <div className="flex items-center gap-1 text-xs text-gray-500 mb-1">
                <span>{msg.sender === "user" ? "You" : msg.name}</span>
                <span>·</span>
                <span>{new Date(msg.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}</span>
              </div>

              {/* Message Bubble */}
              <div
                className={`px-3 py-2 rounded-xl max-w-[80%] shadow-sm text-sm ${
                  msg.sender === "user"
                    ? "bg-blue-600 text-white"
                    : "bg-white text-gray-800 border border-gray-200"
                }`}
              >
                {msg.text}
              </div>

              {/* SQL Output */}
              {msg.sql && (
                <div className="mt-2 w-full max-w-[80%]">
                  <div className="text-xs font-semibold text-gray-700">SQL:</div>
                  <pre className="bg-gray-100 p-2 rounded-md text-xs text-gray-700 overflow-x-auto">
                    {msg.sql}
                  </pre>
                </div>
              )}

              {/* Results Table */}
              {msg.results && (
                <div className="mt-2 w-full max-w-[80%]">
                  <div className="text-xs font-semibold text-gray-700">Results:</div>
                  <Table data={msg.results} />
                </div>
              )}

              {/* Ratings */}
              {msg.sender === "bot" && (
                <div className="flex gap-2 mt-1 text-gray-400 text-xs">
                  <HandThumbUpIcon
                    className="w-4 h-4 cursor-pointer hover:text-green-600"
                    aria-label="Rate response positively"
                  />
                  <HandThumbDownIcon
                    className="w-4 h-4 cursor-pointer hover:text-red-600"
                    aria-label="Rate response negatively"
                  />
                </div>
              )}
            </div>
          ))}
          {loading && (
            <div className="flex items-center gap-2 text-gray-400 text-xs">
              <div className="flex space-x-1">
                <div className="w-1.5 h-1.5 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: "0ms" }}></div>
                <div className="w-1.5 h-1.5 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: "150ms" }}></div>
                <div className="w-1.5 h-1.5 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: "300ms" }}></div>
              </div>
              <span>POS Pal is thinking...</span>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Input */}
        <div className="p-3 border-t bg-white flex gap-2">
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyPress={(e) => e.key === "Enter" && handleAsk()}
            placeholder="Ask about your data..."
            className="flex-1 p-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            aria-label="Enter your question"
          />
          <button
            onClick={handleClear}
            className="px-3 py-2 bg-gray-200 text-gray-700 rounded-lg text-sm hover:bg-gray-300 disabled:bg-gray-100"
            disabled={loading || !question}
            aria-label="Clear input"
          >
            Clear
          </button>
          <button
            onClick={handleAsk}
            disabled={loading || !question.trim()}
            className="px-3 py-2 bg-blue-600 text-white rounded-lg text-sm hover:bg-blue-700 disabled:bg-blue-300"
            aria-label="Send question"
          >
            {loading ? (
              <ArrowPathIcon className="w-4 h-4 animate-spin" />
            ) : (
              "Send"
            )}
          </button>
        </div>
      </div>
    </div>
  );
}