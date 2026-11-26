import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  CloudSun,
  FlaskConical,
  Leaf,
  Sprout,
  Thermometer,
  Droplets,
} from "lucide-react";
import {
  Bar,
  BarChart,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { DashboardLayout } from "../components/Layout";
import { useAuth } from "../context/AuthContext";
import { userApi, weatherApi } from "../services/api";
import type { DashboardSummary, WeatherData } from "../types";

export const DashboardPage: React.FC = () => {
  const { user } = useAuth();
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [weather, setWeather] = useState<WeatherData | null>(null);
  const [weatherNote, setWeatherNote] = useState<string>("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        const dash = await userApi.getDashboard();
        setSummary(dash);
      } catch {
        // handled gracefully
      } finally {
        setLoading(false);
      }

      const loc = user?.profile?.location || "Pune,IN";
      try {
        const w = await weatherApi.current(loc);
        setWeather(w);
      } catch (err: any) {
        setWeatherNote(err?.response?.data?.detail || "Configure OPENWEATHER_API_KEY for live weather.");
      }
    };
    load();
  }, [user]);

  const scanBreakdown = summary
    ? [
        { name: "Healthy", value: summary.healthy_scans, color: "#16a34a" },
        { name: "Diseased", value: summary.diseased_scans, color: "#e11d48" },
      ]
    : [];

  const activityData = summary
    ? [
        { module: "Disease Scans", count: summary.total_disease_scans },
        { module: "Crop Advisor", count: summary.total_crop_recommendations },
        { module: "Soil Tests", count: summary.total_soil_analyses },
      ]
    : [];

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">
              Welcome back, {user?.full_name?.split(" ")[0]}
            </h1>
            <p className="text-sm text-slate-500 mt-0.5">
              {user?.profile?.location ? `Farm Location: ${user.profile.location}` : "Smart Farming. Better Decisions."}
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <Link to="/disease-detection" className="agri-btn-primary">
              <Leaf className="h-4 w-4" />
              Scan Leaf
            </Link>
            <Link to="/crop-recommendation" className="agri-btn-secondary">
              <Sprout className="h-4 w-4" />
              Crop Advisor
            </Link>
          </div>
        </div>

        {/* Stat Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="agri-card p-5">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">Disease Scans</span>
              <Leaf className="h-5 w-5 text-agri-600" />
            </div>
            <p className="text-3xl font-bold text-slate-900 mt-2">{summary?.total_disease_scans ?? 0}</p>
            <p className="text-xs text-slate-500 mt-1">
              {summary?.healthy_scans ?? 0} healthy · {summary?.diseased_scans ?? 0} diseased
            </p>
          </div>

          <div className="agri-card p-5">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">Crop Reports</span>
              <Sprout className="h-5 w-5 text-emerald-600" />
            </div>
            <p className="text-3xl font-bold text-slate-900 mt-2">{summary?.total_crop_recommendations ?? 0}</p>
            <p className="text-xs text-slate-500 mt-1">
              Latest: {summary?.recent_crop_recommendations[0]?.recommended_crop || "None yet"}
            </p>
          </div>

          <div className="agri-card p-5">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">Soil Analyses</span>
              <FlaskConical className="h-5 w-5 text-amber-600" />
            </div>
            <p className="text-3xl font-bold text-slate-900 mt-2">{summary?.total_soil_analyses ?? 0}</p>
            <p className="text-xs text-slate-500 mt-1">
              Latest: {summary?.recent_soil_analyses[0]?.fertility_status || "None yet"}
            </p>
          </div>

          <div className="agri-card p-5 bg-gradient-to-br from-agri-800 to-agri-900 text-white border-0">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold uppercase tracking-wider text-agri-200">Local Weather</span>
              <CloudSun className="h-5 w-5 text-agri-300" />
            </div>
            {weather ? (
              <>
                <p className="text-3xl font-bold mt-2">{weather.temperature_c}°C</p>
                <p className="text-xs text-agri-100 mt-1 flex items-center gap-2">
                  <Droplets className="h-3.5 w-3.5" /> {weather.humidity}% · {weather.description}
                </p>
              </>
            ) : (
              <>
                <p className="text-sm font-semibold mt-2 text-agri-100">Weather Unavailable</p>
                <p className="text-[11px] text-agri-200/90 mt-1 line-clamp-2">{weatherNote}</p>
              </>
            )}
          </div>
        </div>

        {/* Charts Row */}
        <div className="grid lg:grid-cols-2 gap-6">
          <div className="agri-card p-6">
            <h2 className="font-semibold text-slate-900 mb-4">Module Activity Overview</h2>
            <div className="h-56">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={activityData}>
                  <XAxis dataKey="module" tick={{ fontSize: 12 }} />
                  <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#15803d" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="agri-card p-6">
            <h2 className="font-semibold text-slate-900 mb-4">Leaf Health Distribution</h2>
            {summary && summary.total_disease_scans > 0 ? (
              <div className="h-56">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie data={scanBreakdown} dataKey="value" nameKey="name" innerRadius={50} outerRadius={80} paddingAngle={4}>
                      {scanBreakdown.map((entry) => (
                        <Cell key={entry.name} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            ) : (
              <div className="h-56 flex flex-col items-center justify-center text-center text-slate-400">
                <Leaf className="h-10 w-10 mb-2 text-slate-300" />
                <p className="text-sm">No disease scans recorded yet.</p>
                <Link to="/disease-detection" className="text-xs font-semibold text-agri-700 mt-2 hover:underline">
                  Run your first leaf scan →
                </Link>
              </div>
            )}
          </div>
        </div>

        {/* Recent Activity & Quick Access */}
        <div className="grid lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 agri-card p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="font-semibold text-slate-900">Recent Disease Predictions</h2>
              <Link to="/history" className="text-xs font-semibold text-agri-700 hover:underline">
                View All
              </Link>
            </div>
            {loading ? (
              <p className="text-sm text-slate-500">Loading activity...</p>
            ) : summary?.recent_disease_predictions.length ? (
              <div className="divide-y divide-slate-100">
                {summary.recent_disease_predictions.map((item) => (
                  <div key={item.id} className="py-3 flex items-center justify-between gap-4">
                    <div>
                      <p className="text-sm font-semibold text-slate-900">
                        {item.plant_name} — {item.disease_name}
                      </p>
                      <p className="text-xs text-slate-500">{item.image_filename}</p>
                    </div>
                    <span
                      className={`px-2.5 py-1 rounded-full text-xs font-semibold ${
                        item.is_healthy ? "bg-agri-100 text-agri-800" : "bg-rose-100 text-rose-800"
                      }`}
                    >
                      {(item.confidence * 100).toFixed(1)}%
                    </span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-slate-500">No predictions yet. Upload a leaf image to get started.</p>
            )}
          </div>

          <div className="agri-card p-6 space-y-3">
            <h2 className="font-semibold text-slate-900 mb-2">Quick Actions</h2>
            {[
              { to: "/disease-detection", title: "Detect Plant Disease", desc: "Upload a leaf photo" },
              { to: "/crop-recommendation", title: "Recommend Crop", desc: "Enter NPK & climate" },
              { to: "/soil-analysis", title: "Analyze Soil Health", desc: "Check NPK & pH balance" },
              { to: "/weather", title: "Check Weather Guidance", desc: "Spraying & irrigation tips" },
            ].map((q) => (
              <Link
                key={q.to}
                to={q.to}
                className="flex items-center justify-between p-3 rounded-xl border border-slate-100 hover:border-agri-200 hover:bg-agri-50/40 transition"
              >
                <div>
                  <p className="text-sm font-semibold text-slate-900">{q.title}</p>
                  <p className="text-xs text-slate-500">{q.desc}</p>
                </div>
                <ArrowRight className="h-4 w-4 text-slate-400" />
              </Link>
            ))}
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
};
