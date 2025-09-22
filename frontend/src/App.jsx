import { Routes, Route } from "react-router-dom";
import HomePage from "./pages/HomePage";
import SignUpPage from "./pages/SignUpPage";
import SignInPage from "./pages/SignInPage";
import Assessment from "./pages/Assessment";
import { useUser, SignOutButton } from "@clerk/clerk-react";
import { useEffect } from "react";
import axios from "axios";
import ResultPage from "./pages/Result";
import ResultDashboard from "./pages/ResultDashboard";

function App() {
  const { isSignedIn, user } = useUser();

  // Save user to backend
  useEffect(() => {
    if (isSignedIn && user) {
      const saveUser = async () => {
        try {
          await axios.post("http://localhost:5000/api/users", {
            userId: user.id,
            email: user.primaryEmailAddress?.emailAddress,
            username: user.username || user.fullName,
          });
        } catch (err) {
          console.error("Error saving user:", err);
        }
      };
      saveUser();
    }
  }, [isSignedIn, user]);

  return (
    <div>
      {isSignedIn && (
        <div className="flex justify-between items-center p-4 bg-gray-200">
          <h2 className="text-lg font-semibold">
            Welcome, {user.fullName || user.username}
          </h2>
          <SignOutButton />
        </div>
      )}

      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/sign-in/*" element={<SignInPage />} />
        <Route path="/sign-up/*" element={<SignUpPage />} />
        <Route path="/assessment" element={<Assessment />} />
        <Route path="/result" element={<ResultPage />} />
        <Route path="/dashboard" element={<ResultDashboard />} />
      </Routes>
    </div>
  );
}

export default App;
