import React from "react";
import { PublicNavbar, DashboardLayout } from "../components/Layout";
import { useAuth } from "../context/AuthContext";

export const AboutPage: React.FC = () => {
  const { user } = useAuth();
  const content = (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="agri-card p-8 space-y-4">
        <h1 className="text-3xl font-bold text-slate-900">About AgriVision AI</h1>
        <p className="text-slate-600 leading-relaxed">
          AgriVision AI is a full-stack intelligent agriculture assistance platform built as a final-year BCA major
          project. It combines computer vision, tabular machine learning, transparent agronomic rules, and live
          weather telemetry into an accessible tool for farmers.
        </p>
        <div className="grid sm:grid-cols-2 gap-4 pt-2">
          <div className="rounded-xl bg-agri-50 p-4">
            <h2 className="font-bold text-agri-900">Module A: Plant Disease Detection</h2>
            <p className="text-xs text-slate-700 mt-1">
              Transfer-learned MobileNetV2 trained on PlantVillage (38 classes) with data augmentation, stratified
              train/val/test splits, uncertainty thresholding (&lt;60%), and PlantDoc real-world evaluation.
            </p>
          </div>
          <div className="rounded-xl bg-agri-50 p-4">
            <h2 className="font-bold text-agri-900">Module B: Crop Recommendation</h2>
            <p className="text-xs text-slate-700 mt-1">
              Scikit-learn Random Forest classifier trained on 2,200 soil & climate samples across 22 crops using N, P,
              K, pH, temperature, humidity, and rainfall.
            </p>
          </div>
          <div className="rounded-xl bg-slate-50 p-4">
            <h2 className="font-bold text-slate-900">Module C: Soil Health Analysis</h2>
            <p className="text-xs text-slate-700 mt-1">
              Transparent ICAR/FAO-aligned agronomic rule-based evaluation for NPK & pH interpretation, deficiency
              flags, and amendment guidance.
            </p>
          </div>
          <div className="rounded-xl bg-slate-50 p-4">
            <h2 className="font-bold text-slate-900">Module D: Weather Intelligence</h2>
            <p className="text-xs text-slate-700 mt-1">
              Real-time OpenWeatherMap integration translating temperature, wind, humidity, and rain into practical
              spraying and irrigation decisions.
            </p>
          </div>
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
