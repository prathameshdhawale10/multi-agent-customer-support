import { Routes, Route } from "react-router-dom";
import Navbar from "./components/Navbar";
import ChatInterface from "./components/ChatInterface";
import ReviewDashboard from "./components/ReviewDashboard";
import KnowledgePanel from "./components/KnowledgePanel";

export default function App() {
  return (
    <div className="flex h-screen flex-col">
      <Navbar />
      <main className="flex-1 overflow-hidden">
        <Routes>
          <Route path="/" element={<ChatInterface />} />
          <Route path="/review" element={<ReviewDashboard />} />
          <Route path="/knowledge" element={<KnowledgePanel />} />
        </Routes>
      </main>
    </div>
  );
}
