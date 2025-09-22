import { SignUp } from "@clerk/clerk-react";
import { useNavigate } from "react-router-dom";
import { useEffect } from "react";
import { useUser } from "@clerk/clerk-react";

function SignUpPage() {
  const navigate = useNavigate();
  const { isSignedIn, user } = useUser();

  useEffect(() => {
    if (isSignedIn && user) {
      // send to backend API (corrected endpoint + fields)
      fetch("http://localhost:8000/save-user", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          clerk_id: user.id, // match backend field
          email: user.primaryEmailAddress?.emailAddress,
          name: user.fullName || user.username || user.firstName,
        }),
      })
        .then((res) => res.json())
        .then((data) => console.log("User saved:", data))
        .catch((err) => console.error("Error saving user:", err));

      navigate("/");
    }
  }, [isSignedIn, user, navigate]);

  return <SignUp path="/sign-up" routing="path" signInUrl="/sign-in" />;
}

export default SignUpPage;
