import React from "react";
import { useLocation, useNavigate } from "react-router-dom";
import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";

const COLORS = ["#ef4444", "#22c55e"]; // Red for AI, Green for Human

const Result = () => {
  const location = useLocation();
  const navigate = useNavigate();

  // Data passed from Assessment.jsx
  const { question, answer, analysis } = location.state || {};

  if (!question || !answer || !analysis) {
    return (
      <div className="flex flex-col items-center justify-center h-screen bg-gray-50">
        <p className="text-red-500 font-semibold text-lg">No result data available.</p>
        <button
          onClick={() => navigate("/assessment")}
          className="mt-4 px-6 py-2 bg-blue-600 text-white rounded-lg shadow hover:bg-blue-700 transition"
        >
          Go Back to Assessment
        </button>
      </div>
    );
  }

  // Prepare data for graph
  const chartData = [
    { name: "AI-generated", value: analysis.ai_percentage || 0 },
    { name: "Human-written", value: analysis.human_percentage || 0 },
  ];

  return (
    <div className="max-w-4xl mx-auto p-6 bg-white shadow-lg rounded-xl mt-6">
      <h2 className="text-3xl font-bold mb-6 text-center text-gray-800">
        Assessment Report
      </h2>

      {/* Question */}
      <div className="mb-6">
        <h3 className="font-semibold text-gray-700">Question:</h3>
        <p className="p-3 bg-gray-100 rounded-md mt-2">{question}</p>
      </div>

      {/* Answer */}
      <div className="mb-6">
        <h3 className="font-semibold text-gray-700">Your Answer:</h3>
        <p className="p-3 bg-gray-50 border rounded-md mt-2">{answer}</p>
      </div>

      {/* Sentence-level Highlighting */}
      {analysis.sentence_scores && analysis.sentence_scores.length > 0 && (
        <div className="mb-6">
          <h3 className="font-semibold text-gray-700">Sentence-level Analysis:</h3>
          <div className="space-y-2 mt-2">
            {analysis.sentence_scores.map((s, idx) => (
              <p
                key={idx}
                className={`p-2 rounded-md text-sm ${
                  s.label === "AI" ? "bg-red-100 text-red-700" : "bg-green-100 text-green-700"
                }`}
              >
                {s.sentence}{" "}
                <span className="text-xs text-gray-500">
                  ({s.ai_percentage}% AI | {s.human_percentage}% Human)
                </span>
              </p>
            ))}
          </div>
        </div>
      )}

      {/* Analysis Summary */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6 text-center">
        <div className="p-4 border rounded-lg bg-gray-50">
          <p className="font-semibold text-gray-600">Prediction</p>
          <p className="text-lg font-bold text-gray-800">{analysis.prediction}</p>
        </div>
        <div className="p-4 border rounded-lg bg-gray-50">
          <p className="font-semibold text-gray-600">AI Probability</p>
          <p className="text-lg font-bold text-red-500">{analysis.ai_percentage}%</p>
        </div>
        <div className="p-4 border rounded-lg bg-gray-50">
          <p className="font-semibold text-gray-600">Human Probability</p>
          <p className="text-lg font-bold text-green-500">{analysis.human_percentage}%</p>
        </div>
      </div>

      {/* Graph (AI vs Human) */}
      <div className="w-full h-72 mb-8">
        <ResponsiveContainer>
          <PieChart>
            <Pie
              data={chartData}
              cx="50%"
              cy="50%"
              outerRadius={100}
              label
              dataKey="value"
            >
              {chartData.map((entry, index) => (
                <Cell
                  key={`cell-${index}`}
                  fill={COLORS[index % COLORS.length]}
                />
              ))}
            </Pie>
            <Tooltip />
            <Legend />
          </PieChart>
        </ResponsiveContainer>
      </div>

      {/* Similar Neighbors */}
      {analysis.neighbors && analysis.neighbors.length > 0 && (
        <div className="mb-6">
          <h3 className="font-semibold text-gray-700">Similar Answers:</h3>
          <ul className="list-disc ml-6 mt-2 space-y-1">
            {analysis.neighbors.map((n, idx) => (
              <li key={idx} className="text-sm text-gray-600">
                <span className="font-semibold">{n.label}:</span> {n.text}{" "}
                <span className="text-gray-500 text-xs">
                  (distance: {n.distance.toFixed(3)})
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}

      <div className="text-center">
        <button
          onClick={() => navigate("/assessment")}
          className="mt-4 px-6 py-2 bg-green-600 text-white rounded-lg shadow hover:bg-green-700 transition"
        >
          Take Another Question
        </button>
      </div>
    </div>
  );
};

export default Result;
