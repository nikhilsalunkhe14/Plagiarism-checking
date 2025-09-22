import express from "express";
import User from "../models/User.js";

const router = express.Router();

// @desc   Create new user after signup
// @route  POST /api/users
router.post("/", async (req, res) => {
  try {
    const { clerkId, email, username } = req.body;

    // check if already exists
    let user = await User.findOne({ clerkId });
    if (user) {
      return res.status(200).json(user);
    }

    // create new user
    user = new User({ clerkId, email, username });
    await user.save();

    res.status(201).json(user);
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
});

export default router;
