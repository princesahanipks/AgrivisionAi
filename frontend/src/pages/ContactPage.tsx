import React, { useState } from "react";
import { CheckCircle2, HelpCircle, Mail, Send } from "lucide-react";
import { DashboardLayout, PublicNavbar } from "../components/Layout";
import { useAuth } from "../context/AuthContext";

export const ContactPage: React.FC = () => {
  const { user } = useAuth();
  const [submitted, setSubmitted] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitted(true);
  };

  const content = (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="agri-card p-8">
        <div className="flex items-center gap-2.5 mb-3">
          <HelpCircle className="h-6 w-6 text-agri-700" />
          <h1 className="text-2xl font-bold text-slate-900">Help & Contact</h1>
        </div>
        <p className="text-sm text-slate-600 mb-6">
          Need assistance using AgriVision AI or configuring your weather API key? Review the quick tips below or send
          a message.
        </p>

        <div className="grid md:grid-cols-2 gap-6">
          <div className="space-y-3 text-sm text-slate-600">
            <h2 className="font-semibold text-slate-900">Frequently Asked Questions</h2>
            <div className="rounded-xl bg-slate-50 p-4">
              <p className="font-semibold text-slate-800">How accurate is Plant Disease Detection?</p>
              <p className="text-xs mt-1">
                The model is trained on PlantVillage lab-style leaf images. Field photos with cluttered backgrounds may
                trigger an uncertainty warning. Always verify before chemical treatment.
              </p>
            </div>
            <div className="rounded-xl bg-slate-50 p-4">
              <p className="font-semibold text-slate-800">Why does Weather say API key not configured?</p>
              <p className="text-xs mt-1">
                Set <code>OPENWEATHER_API_KEY</code> in your backend <code>.env</code> file and restart FastAPI.
              </p>
            </div>
            <div className="flex items-center gap-2 text-xs text-slate-500 pt-2">
              <Mail className="h-4 w-4 text-agri-700" />
              <span>support@agrivision-ai.local</span>
            </div>
          </div>

          <form onSubmit={handleSubmit} className="space-y-3">
            {submitted && (
              <div className="flex items-center gap-2 rounded-xl bg-agri-50 border border-agri-200 p-3 text-xs text-agri-800">
                <CheckCircle2 className="h-4 w-4" />
                Thank you! Your inquiry has been noted.
              </div>
            )}
            <input type="text" required placeholder="Your Name" className="agri-input" />
            <input type="email" required placeholder="Your Email" className="agri-input" />
            <textarea rows={4} required placeholder="Describe your question or issue..." className="agri-input" />
            <button type="submit" className="agri-btn-primary w-full">
              <Send className="h-4 w-4" /> Send Message
            </button>
          </form>
        </div>
      </div>
    </div>
  );

  if (user) {
    return <DashboardLayout>{content}</DashboardLayout>;
  }
  return (
    <div className="min-h-screen bg-slate-50">
      <PublicNavbar />
      <div className="py-10 px-4">{content}</div>
    </div>
  );
};
