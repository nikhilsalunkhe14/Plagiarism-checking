import User from "../models/User.js";

// Save user from Clerk to MongoDB
export const saveUser = async (req, res) => {
  try {
    const { clerkId, email, username } = req.body;

    // check if user already exists
    const existingUser = await User.findOne({ clerkId });
    if (existingUser) {
      return res.status(200).json(existingUser);
    }

    // create new user
    const newUser = new User({
      clerkId,
      email,
      username,
    });

    await newUser.save();
    res.status(201).json(newUser);
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
};
