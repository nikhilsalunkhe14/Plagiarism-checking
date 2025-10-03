import React, { useState, useEffect } from "react";
import VoiceTextInput from "../components/VoiceTextInput";
import { useNavigate } from "react-router-dom";
import { useUser } from "@clerk/clerk-react";
// eslint-disable-next-line no-unused-vars
import { motion } from "framer-motion";

const Assessment = () => {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [started, setStarted] = useState(false);

  const navigate = useNavigate();
  const { user } = useUser();

  // ✅ Fetch random question on mount
  useEffect(() => {
    let mounted = true;
    (async () => {
      setLoading(true);
      setError("");
      try {
        const res = await fetch("http://127.0.0.1:8000/generate-question?source=ollama");
        const data = await res.json();

        if (mounted) {
          const cleanQuestion = data?.question
            ? data.question.split(/[.?!]/)[0].trim()
            : "Describe how you would prioritize conflicting tasks.";
          setQuestion(cleanQuestion);
        }
      } catch (err) {
        console.error("Error fetching question:", err);
        if (mounted) {
          setQuestion("Describe how you would prioritize conflicting tasks.");
          setError("Could not fetch question. Using a fallback.");
        }
      } finally {
        setLoading(false);
      }
    })();
    return () => {
      mounted = false;
    };
  }, []);

  // ✅ Handle Submit
  const handleSubmit = async (e) => {
    e?.preventDefault?.();
    if (!answer.trim()) {
      alert("Please type or speak your answer first.");
      return;
    }

    try {
      // Save user answer in DB
      await fetch("http://127.0.0.1:8000/submit-answer", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          user_id: user?.id || "guest",
          question,
          answer,
        }),
      });

      // Send to detector
      const res = await fetch("http://127.0.0.1:8000/detector/check-answer", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ answer }),
      });

      const analysis = await res.json();

      // ✅ Navigate with full data
      navigate("/result", { state: { question, answer, analysis } });
    } catch (err) {
      console.error("Error submitting answer:", err);
      alert("Failed to check answer. Make sure backend is running.");
    }
  };

  if (!started) {
    return (
      <div className="flex justify-center items-center h-screen">
        <motion.button
          onClick={() => setStarted(true)}
          className="px-6 py-3 bg-green-600 text-white rounded-lg shadow-md hover:bg-green-700"
          whileHover={{ scale: 1.1 }}
          whileTap={{ scale: 0.95 }}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
        >
          Start Assessment
        </motion.button>
      </div>
    );
  }

  return (
    <motion.div
      className="max-w-2xl mx-auto p-6"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.6 }}
    >
      {/* ✅ Dynamic username */}
      {user && (
        <motion.h2
          className="text-lg font-semibold mb-6"
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
        >
          Welcome, {user.firstName || user.username || user.id}
        </motion.h2>
      )}

      {loading ? (
        <p>Loading question...</p>
      ) : (
        <>
          <motion.h3
            className="text-xl font-semibold mb-4"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            {question}
          </motion.h3>

          <VoiceTextInput value={answer} onChange={setAnswer} />
          {error && <p className="text-red-500 mt-2">{error}</p>}

          <motion.button
            onClick={handleSubmit}
            className="mt-4 px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            Submit Answer
          </motion.button>
        </>
      )}
    </motion.div>
  );
};

export default Assessment;
