import React, { useState, useEffect } from "react";

function ResultDashboard({ result }) {
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (result) {
      setLoading(true);
      const timer = setTimeout(() => {
        setLoading(false);
      }, 1200); // fake scan delay like GPTZero
      return () => clearTimeout(timer);
    }
  }, [result]);

  if (!result) return null;

  if (loading) {
    return (
      <div className="mt-6 text-center">
        <p className="text-lg font-medium text-gray-600">🔍 Scanning your text...</p>
        <div className="w-full bg-gray-200 h-4 rounded mt-4 animate-pulse"></div>
      </div>
    );
  }

  return (
    <div className="mt-6">
      <h3 className="text-xl font-semibold mb-4">Detailed Report</h3>

      <div className="space-y-6">
        {/* AI Probability */}
        <div>
          <p className="font-semibold">AI Generated Style</p>
          <div className="w-full bg-gray-200 rounded h-4">
            <div
              className="bg-yellow-500 h-4 rounded"
              style={{ width: `${result.aiScore}%` }}
            ></div>
          </div>
          <p className="mt-1 text-sm text-gray-700">{result.aiScore}% AI-like</p>
        </div>

        {/* Human Probability */}
        <div>
          <p className="font-semibold">Human Style</p>
          <div className="w-full bg-gray-200 rounded h-4">
            <div
              className="bg-green-500 h-4 rounded"
              style={{ width: `${result.humanScore}%` }}
            ></div>
          </div>
          <p className="mt-1 text-sm text-gray-700">{result.humanScore}% Human-like</p>
        </div>

        {/* Plagiarism */}
        <div>
          <p className="font-semibold">Plagiarism Check</p>
          <div className="w-full bg-gray-200 rounded h-4">
            <div
              className="bg-red-500 h-4 rounded"
              style={{ width: `${result.plagiarism}%` }}
            ></div>
          </div>
          <p className="mt-1 text-sm text-gray-700">
            {result.plagiarism}% matching with previous submissions
          </p>
        </div>

        {/* Highlighted Text */}
        {result.highlighted && result.highlighted.length > 0 && (
          <div className="mt-6">
            <p className="font-semibold mb-2">Highlighted Answer</p>
            <p className="leading-relaxed text-lg">
              {result.highlighted.map((token, i) => (
                <span
                  key={i}
                  className={
                    token.type === "ai"
                      ? "bg-yellow-200 underline decoration-yellow-600 decoration-2"
                      : "bg-green-100"
                  }
                >
                  {token.word + " "}
                </span>
              ))}
            </p>
          </div>
        )}
      </div>
    </div>
  );
}

export default ResultDashboard;
