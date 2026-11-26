import React from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import {
  ArrowRight,
  CloudSun,
  FlaskConical,
  Leaf,
  ShieldCheck,
  Sprout,
  TrendingUp,
} from "lucide-react";
import { PublicNavbar } from "../components/Layout";

const features = [
  {
    icon: Leaf,
    title: "Plant Disease Detection",
    desc: "Upload leaf photos for MobileNetV2 deep-learning screening across 38 PlantVillage crop-disease classes with confidence & management guidance.",
  },
  {
    icon: Sprout,
    title: "Crop Recommendation",
    desc: "Random Forest model trained on N, P, K, pH, temperature, humidity, and rainfall to suggest suitable crops with environmental fit.",
  },
  {
    icon: FlaskConical,
    title: "Soil Health Analysis",
    desc: "Transparent agronomic rule-based evaluation of soil NPK, pH, moisture, and texture with clear deficiency indicators.",
  },
  {
    icon: CloudSun,
    title: "Live Weather Guidance",
    desc: "Real-time OpenWeatherMap telemetry translated into actionable spraying, irrigation, and frost/heat protection advice.",
  },
  {
    icon: TrendingUp,
    title: "Farmer Analytics & History",
    desc: "Interactive charts, searchable prediction records, and one-click PDF report exports for every scan and soil test.",
  },
  {
    icon: ShieldCheck,
    title: "Honest & Transparent AI",
    desc: "Low-confidence uncertainty flags and clear distinction between ML predictions and rule-based agronomic thresholds.",
  },
];

export const LandingPage: React.FC = () => {
  return (
    <div className="min-h-screen flex flex-col bg-white">
      <PublicNavbar />

      <section className="relative overflow-hidden bg-gradient-to-b from-agri-50/80 via-white to-white pt-16 pb-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid lg:grid-cols-2 gap-12 items-center">
            <motion.div
              initial={{ opacity: 0, y: 18 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.45 }}
            >
              <span className="inline-flex items-center gap-2 rounded-full bg-agri-100 px-3.5 py-1 text-xs font-semibold text-agri-800 mb-5">
                <Sprout className="h-3.5 w-3.5" />
                Intelligent Agriculture Assistance Platform
              </span>
              <h1 className="text-4xl sm:text-5xl font-extrabold text-slate-900 tracking-tight leading-tight">
                Smart Farming. <br />
                <span className="text-agri-700">Better Decisions.</span> <br />
                Sustainable Future.
              </h1>
              <p className="mt-5 text-lg text-slate-600 leading-relaxed max-w-xl">
                AgriVision AI empowers farmers and agronomists with real machine-learning models for
                plant disease screening, crop suitability, soil health diagnostics, and weather-driven field guidance.
              </p>
              <div className="mt-8 flex flex-wrap gap-4">
                <Link to="/register" className="agri-btn-primary px-6 py-3 text-base">
                  Start Free Account
                  <ArrowRight className="h-4 w-4" />
                </Link>
                <Link to="/about" className="agri-btn-secondary px-6 py-3 text-base">
                  Explore Architecture
                </Link>
              </div>
            </motion.div>

            <motion.div
              initial={{ opacity: 0, scale: 0.97 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.5, delay: 0.1 }}
              className="agri-card p-6 bg-gradient-to-br from-agri-900 to-agri-800 text-white border-0 shadow-xl"
            >
              <div className="flex items-center justify-between border-b border-white/15 pb-4 mb-5">
                <div>
                  <p className="text-xs uppercase tracking-wider text-agri-200 font-semibold">Live Platform Capabilities</p>
                  <p className="text-xl font-bold mt-1">4 Core Intelligence Modules</p>
                </div>
                <div className="h-11 w-11 rounded-2xl bg-white/10 flex items-center justify-center">
                  <Leaf className="h-6 w-6 text-agri-300" />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div className="rounded-xl bg-white/10 p-4">
                  <p className="text-2xl font-bold text-agri-300">38</p>
                  <p className="text-xs text-agri-100 mt-1">PlantVillage Disease Classes (MobileNetV2)</p>
                </div>
                <div className="rounded-xl bg-white/10 p-4">
                  <p className="text-2xl font-bold text-agri-300">22</p>
                  <p className="text-xs text-agri-100 mt-1">Crop Varieties (Random Forest Classifier)</p>
                </div>
                <div className="rounded-xl bg-white/10 p-4">
                  <p className="text-2xl font-bold text-agri-300">NPK+pH</p>
                  <p className="text-xs text-agri-100 mt-1">Transparent Agronomic Soil Scoring</p>
                </div>
                <div className="rounded-xl bg-white/10 p-4">
                  <p className="text-2xl font-bold text-agri-300">PDF</p>
                  <p className="text-xs text-agri-100 mt-1">Exportable Field & Lab Reports</p>
                </div>
              </div>
            </motion.div>
          </div>
        </div>
      </section>

      <section className="py-16 bg-slate-50 border-t border-slate-200/70">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-2xl mx-auto mb-12">
            <h2 className="text-3xl font-bold text-slate-900">Built for Real-World Precision Farming</h2>
            <p className="mt-3 text-slate-600">
              Every module is backed by trained models, documented datasets, and persistent user history.
            </p>
          </div>
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {features.map((f) => {
              const Icon = f.icon;
              return (
                <div key={f.title} className="agri-card p-6 hover:shadow-md transition">
                  <div className="h-11 w-11 rounded-xl bg-agri-50 text-agri-700 flex items-center justify-center mb-4">
                    <Icon className="h-5 w-5" />
                  </div>
                  <h3 className="font-semibold text-lg text-slate-900">{f.title}</h3>
                  <p className="mt-2 text-sm text-slate-600 leading-relaxed">{f.desc}</p>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      <footer className="mt-auto py-8 border-t border-slate-200 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-sm text-slate-500">
          <p>© {new Date().getFullYear()} AgriVision AI — BCA Major Project</p>
          <div className="flex gap-6">
            <Link to="/about" className="hover:text-agri-700">About</Link>
            <Link to="/contact" className="hover:text-agri-700">Help & Contact</Link>
            <Link to="/login" className="hover:text-agri-700">Sign In</Link>
          </div>
        </div>
      </footer>
    </div>
  );
};
