import React, { useEffect, useState } from "react";
import { CloudRain, CloudSun, Droplets, Loader2, MapPin, Search, Thermometer, Wind } from "lucide-react";
import { DashboardLayout } from "../components/Layout";
import { useAuth } from "../context/AuthContext";
import { weatherApi } from "../services/api";
import type { WeatherData } from "../types";

export const WeatherPage: React.FC = () => {
  const { user } = useAuth();
  const [location, setLocation] = useState(user?.profile?.location || "Pune,IN");
  const [weather, setWeather] = useState<WeatherData | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const fetchWeather = async (loc: string) => {
    if (!loc.trim()) return;
    setLoading(true);
    setError("");
    try {
      const data = await weatherApi.current(loc.trim());
      setWeather(data);
    } catch (err: any) {
      setWeather(null);
      setError(err?.response?.data?.detail || "Unable to fetch weather data.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchWeather(location);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    fetchWeather(location);
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">Agricultural Weather Dashboard</h1>
            <p className="text-sm text-slate-500 mt-1">
              Live OpenWeatherMap telemetry with spraying, irrigation, and crop protection guidance.
            </p>
          </div>
          <form onSubmit={handleSubmit} className="flex gap-2 w-full sm:w-auto">
            <div className="relative flex-1 sm:w-64">
              <MapPin className="h-4 w-4 text-slate-400 absolute left-3 top-3" />
              <input
                type="text"
                value={location}
                onChange={(e) => setLocation(e.target.value)}
                placeholder="City, Country (e.g. Pune,IN)"
                className="agri-input pl-9"
              />
            </div>
            <button type="submit" disabled={loading} className="agri-btn-primary">
              <Search className="h-4 w-4" />
              Check
            </button>
          </form>
        </div>

        {loading && (
          <div className="agri-card p-12 flex flex-col items-center justify-center text-slate-500">
            <Loader2 className="h-8 w-8 animate-spin text-agri-700 mb-2" />
            <p className="text-sm">Fetching live weather from OpenWeatherMap...</p>
          </div>
        )}

        {error && !loading && (
          <div className="agri-card p-6 border-amber-200 bg-amber-50/70">
            <h2 className="font-semibold text-amber-900">Weather API Notice</h2>
            <p className="text-sm text-amber-800 mt-1">{error}</p>
            <p className="text-xs text-amber-700 mt-2">
              To enable live weather, obtain a free API key from{" "}
              <a
                href="https://openweathermap.org/api"
                target="_blank"
                rel="noreferrer"
                className="underline font-semibold"
              >
                openweathermap.org
              </a>{" "}
              and set <code>OPENWEATHER_API_KEY</code> in <code>.env</code>.
            </p>
          </div>
        )}

        {weather && !loading && (
          <div className="space-y-6">
            <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
              <div className="agri-card p-5 bg-gradient-to-br from-agri-800 to-agri-900 text-white border-0">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold uppercase text-agri-200">
                    {weather.location}
                    {weather.country ? `, ${weather.country}` : ""}
                  </span>
                  <CloudSun className="h-5 w-5 text-agri-300" />
                </div>
                <p className="text-4xl font-extrabold mt-2">{weather.temperature_c}°C</p>
                <p className="text-xs text-agri-100 mt-1">
                  Feels like {weather.feels_like_c}°C · {weather.description}
                </p>
              </div>

              <div className="agri-card p-5">
                <div className="flex items-center justify-between text-slate-500">
                  <span className="text-xs font-semibold uppercase">Humidity</span>
                  <Droplets className="h-5 w-5 text-sky-600" />
                </div>
                <p className="text-3xl font-bold text-slate-900 mt-2">{weather.humidity}%</p>
                <p className="text-xs text-slate-500 mt-1">Relative atmospheric moisture</p>
              </div>

              <div className="agri-card p-5">
                <div className="flex items-center justify-between text-slate-500">
                  <span className="text-xs font-semibold uppercase">Wind Speed</span>
                  <Wind className="h-5 w-5 text-teal-600" />
                </div>
                <p className="text-3xl font-bold text-slate-900 mt-2">{weather.wind_speed_ms} m/s</p>
                <p className="text-xs text-slate-500 mt-1">Spraying drift threshold: 5.5 m/s</p>
              </div>

              <div className="agri-card p-5">
                <div className="flex items-center justify-between text-slate-500">
                  <span className="text-xs font-semibold uppercase">Rainfall (1h)</span>
                  <CloudRain className="h-5 w-5 text-indigo-600" />
                </div>
                <p className="text-3xl font-bold text-slate-900 mt-2">
                  {weather.rain_1h_mm !== null && weather.rain_1h_mm !== undefined ? `${weather.rain_1h_mm} mm` : "0 mm"}
                </p>
                <p className="text-xs text-slate-500 mt-1">Cloud cover: {weather.clouds_pct ?? 0}%</p>
              </div>
            </div>

            <div className="agri-card p-6">
              <div className="flex items-center gap-2 mb-3">
                <Thermometer className="h-5 w-5 text-agri-700" />
                <h2 className="font-semibold text-slate-900">Actionable Farming Weather Guidance</h2>
              </div>
              <ul className="space-y-2.5">
                {weather.farming_guidance.map((tip, idx) => (
                  <li key={idx} className="flex items-start gap-2.5 rounded-xl bg-agri-50/70 p-3 text-sm text-slate-800">
                    <span className="h-2 w-2 rounded-full bg-agri-600 mt-1.5 shrink-0" />
                    <span>{tip}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
};
