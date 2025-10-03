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
// eslint-disable-next-line no-unused-vars
import { motion } from "framer-motion";  // ✅ now actually used

const COLORS = ["#ef4444", "#22c55e"]; // Red for AI, Green for Human

const Result = () => {
  const location = useLocation();
  const navigate = useNavigate();

  // Data passed from Assessment.jsx
  const { question, answer, analysis } = location.state || {};

  if (!question || !answer || !analysis) {
    return (
      <motion.div
        className="flex flex-col items-center justify-center h-screen bg-gray-50"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
      >
        <p className="text-red-500 font-semibold text-lg">No result data available.</p>
        <motion.button
          onClick={() => navigate("/assessment")}
          className="mt-4 px-6 py-2 bg-blue-600 text-white rounded-lg shadow hover:bg-blue-700 transition"
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
        >
          Go Back to Assessment
        </motion.button>
      </motion.div>
    );
  }

  // Prepare data for graph
  const chartData = [
    { name: "AI-generated", value: analysis.ai_percentage || 0 },
    { name: "Human-written", value: analysis.human_percentage || 0 },
  ];

  return (
    <motion.div
      className="max-w-4xl mx-auto p-6 bg-white shadow-lg rounded-xl mt-6"
      initial={{ opacity: 0, y: 30 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6 }}
    >
      <motion.h2
        className="text-3xl font-bold mb-6 text-center text-gray-800"
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{ duration: 0.5 }}
      >
        Assessment Report
      </motion.h2>

      {/* Question */}
      <motion.div
        className="mb-6"
        initial={{ opacity: 0, x: -20 }}
        animate={{ opacity: 1, x: 0 }}
      >
        <h3 className="font-semibold text-gray-700">Question:</h3>
        <p className="p-3 bg-gray-100 rounded-md mt-2">{question}</p>
      </motion.div>

      {/* Answer */}
      <motion.div
        className="mb-6"
        initial={{ opacity: 0, x: 20 }}
        animate={{ opacity: 1, x: 0 }}
      >
        <h3 className="font-semibold text-gray-700">Your Answer:</h3>
        <p className="p-3 bg-gray-50 border rounded-md mt-2">{answer}</p>
      </motion.div>

      {/* Analysis Summary */}
      <motion.div
        className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6 text-center"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
      >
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
      </motion.div>

      {/* Graph */}
      <motion.div
        className="w-full h-72 mb-8"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.3 }}
      >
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
      </motion.div>

      <div className="text-center">
        <motion.button
          onClick={() => navigate("/assessment")}
          className="mt-4 px-6 py-2 bg-green-600 text-white rounded-lg shadow hover:bg-green-700 transition"
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
        >
          Take Another Question
        </motion.button>
      </div>
    </motion.div>
  );
};

export default Result;
