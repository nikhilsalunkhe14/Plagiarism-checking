// src/pages/AssessmentStart.jsx
import { useNavigate } from "react-router-dom";
import { SignedIn, SignedOut, RedirectToSignIn, useUser } from "@clerk/clerk-react";

export default function AssessmentStart() {
  const navigate = useNavigate();
  const { user } = useUser();

  return (
    <>
      <SignedIn>
        <div style={{ maxWidth: 720, margin: "80px auto", padding: "0 16px", textAlign: "center" }}>
          <h1 style={{ fontSize: 28, marginBottom: 12 }}>Situation-Based Assessment</h1>
          <p style={{ color: "#6b7280", marginBottom: 28 }}>
            Hi {user?.firstName || user?.username || "there"} — click start to get a random scenario.
          </p>

          <button
            onClick={() => navigate("/assessment")}
            style={{
              padding: "12px 18px",
              background: "#4f46e5",
              color: "white",
              border: "none",
              borderRadius: 12,
              fontSize: 16,
              cursor: "pointer",
              boxShadow: "0 6px 16px rgba(79,70,229,0.25)"
            }}
          >
            ▶ Start Assessment
          </button>
        </div>
      </SignedIn>

      <SignedOut>
        <RedirectToSignIn />
      </SignedOut>
    </>
  );
}
