import React, { useState, useRef } from "react";

const VoiceTextInput = ({ value, onChange }) => {
  const [isListening, setIsListening] = useState(false);
  const recognitionRef = useRef(null);

  const startListening = () => {
    if (!("webkitSpeechRecognition" in window)) {
      alert("Your browser does not support Speech Recognition");
      return;
    }

    const SpeechRecognition =
      window.SpeechRecognition || window.webkitSpeechRecognition;
    recognitionRef.current = new SpeechRecognition();
    recognitionRef.current.continuous = true;
    recognitionRef.current.interimResults = true;
    recognitionRef.current.lang = "en-US";

    recognitionRef.current.onresult = (event) => {
      let transcript = "";
      for (let i = event.resultIndex; i < event.results.length; i++) {
        transcript += event.results[i][0].transcript;
      }
      onChange(transcript); // update parent text box
    };

    try {
      recognitionRef.current.start();
      setIsListening(true);
    } catch (err) {
      console.error("Speech recognition start error:", err);
    }
  };

  const stopListening = () => {
    if (!recognitionRef.current) return;
    try {
      recognitionRef.current.stop();
      setIsListening(false);
    } catch (err) {
      console.error("Speech recognition stop error:", err);
    }
  };

  return (
    <div style={{ display: "grid", gap: 8 }}>
      <textarea
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder="Type or speak your answer..."
        rows={5}
        className="p-2 border rounded-md"
      />
      <button
        onClick={isListening ? stopListening : startListening}
        className={`p-2 rounded-md ${
          isListening ? "bg-red-500 text-white" : "bg-blue-500 text-white"
        }`}
      >
        {isListening ? "Stop Listening" : "Start Voice Input"}
      </button>
    </div>
  );
};

export default VoiceTextInput;
