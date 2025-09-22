import React from "react";
import { useUser, UserButton } from "@clerk/clerk-react";

export default function Dashboard() {
  const { user } = useUser();

  return (
    <div style={{ padding: "2rem" }}>
      <h1>Welcome, {user?.firstName || user?.emailAddresses[0]?.emailAddress}!</h1>
      <p>You are now signed in.</p>
      <UserButton afterSignOutUrl="/" />
    </div>
  );
}
