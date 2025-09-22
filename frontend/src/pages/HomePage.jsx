import React from "react";
import { useUser, useClerk } from "@clerk/clerk-react";
import { useNavigate } from "react-router-dom";

const HomePage = () => {
  const { user } = useUser();
  const { signOut } = useClerk();
  const navigate = useNavigate();

  const handleSignOut = async () => {
    await signOut();
    window.location.href = "/sign-in"; // Redirect after sign-out
  };

  const handleStartAssessment = () => {
    navigate("/assessment"); // ✅ Navigate to Assessment page
  };

  return (
    <div style={{ textAlign: "center", marginTop: "50px" }}>
      <h1>Welcome, {user?.primaryEmailAddress?.emailAddress || "Guest"}!</h1>
      <p>You are signed in.</p>

      {/* ✅ Start Assessment Button */}
      <button
        onClick={handleStartAssessment}
        style={{
          marginTop: "20px",
          padding: "12px 24px",
          fontSize: "16px",
          backgroundColor: "#4CAF50",
          color: "white",
          border: "none",
          borderRadius: "5px",
          cursor: "pointer"
        }}
      >
        Start Assessment
      </button>

      {/* Sign Out Button */}
      <br />
      <button
        onClick={handleSignOut}
        style={{
          marginTop: "20px",
          padding: "10px 20px",
          fontSize: "16px",
          backgroundColor: "#f44336",
          color: "white",
          border: "none",
          borderRadius: "5px",
          cursor: "pointer"
        }}
      >
        Sign Out
      </button>
    </div>
  );
};

export default HomePage;
