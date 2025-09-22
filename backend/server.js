import express from "express";
import mongoose from "mongoose";
import cors from "cors";

const app = express();
app.use(cors());
app.use(express.json());

// Connect MongoDB
mongoose.connect("mongodb+srv://nsalunkhe22it_db_user:<Nikhil0914>@candid.l2zulpl.mongodb.net/testdb?retryWrites=true&w=majority&appName=candid", {
  useNewUrlParser: true,
  useUnifiedTopology: true,
});

const userSchema = new mongoose.Schema({
  userId: String,
  email: String,
  username: String,
});

const User = mongoose.model("users", userSchema);

// 🔹 Save user on sign-in
app.post("/api/users", async (req, res) => {
  try {
    const { userId, email, username } = req.body;

    // prevent duplicates
    let user = await User.findOne({ userId });
    if (!user) {
      user = new User({ userId, email, username });
      await user.save();
    }

    res.json({ success: true, user });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

app.listen(5000, () => console.log("✅ Server running on port 5000"));
