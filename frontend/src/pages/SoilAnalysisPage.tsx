import React, { useState } from "react";
import { Download, FlaskConical, Info, Loader2 } from "lucide-react";
import { DashboardLayout } from "../components/Layout";
import { reportApi, soilApi } from "../services/api";
import type { SoilAnalysis } from "../types";

export const SoilAnalysisPage: React.FC = () => {
  const [form, setForm] = useState({
    nitrogen: "55",
    phosphorus: "38",
    potassium: "45",
    ph: "6.6",
    moisture: "42",
    soil_type: "Loamy",
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<SoilAnalysis | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const data = await soilApi.analyze({
        nitrogen: Number(form.nitrogen),
        phosphorus: Number(form.phosphorus),
        potassium: Number(form.potassium),
        ph: Number(form.ph),
        moisture: form.moisture ? Number(form.moisture) : null,
        soil_type: form.soil_type || null,
      });
      setResult(data);
    } catch (err: any) {
      setError(err?.response?.data?.detail || "Failed to analyze soil parameters.");
    } finally {
      setLoading(false);
    }
  };

  const badgeColor = (status: string) => {
    if (status === "Optimal") return "bg-agri-100 text-agri-800";
    if (status === "High") return "bg-sky-100 text-sky-800";
    return "bg-amber-100 text-amber-800";
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Soil Health Analysis</h1>
          <p className="text-sm text-slate-500 mt-1">
            Transparent agronomic rule-based evaluation of soil NPK, pH, moisture, and texture.
          </p>
        </div>

        <div className="grid lg:grid-cols-12 gap-6">
          <form onSubmit={handleSubmit} className="lg:col-span-5 agri-card p-6 space-y-4">
            <h2 className="font-semibold text-slate-900">Measured Soil Test Values</h2>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Nitrogen (kg/ha)</label>
                <input
                  type="number"
                  required
                  min={0}
                  max={300}
                  step="0.1"
                  value={form.nitrogen}
                  onChange={(e) => setForm({ ...form, nitrogen: e.target.value })}
                  className="agri-input"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Phosphorus (kg/ha)</label>
                <input
                  type="number"
                  required
                  min={0}
                  max={300}
                  step="0.1"
                  value={form.phosphorus}
                  onChange={(e) => setForm({ ...form, phosphorus: e.target.value })}
                  className="agri-input"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Potassium (kg/ha)</label>
                <input
                  type="number"
                  required
                  min={0}
                  max={300}
                  step="0.1"
                  value={form.potassium}
                  onChange={(e) => setForm({ ...form, potassium: e.target.value })}
                  className="agri-input"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Soil pH (0–14)</label>
                <input
                  type="number"
                  required
                  min={0}
                  max={14}
                  step="0.1"
                  value={form.ph}
                  onChange={(e) => setForm({ ...form, ph: e.target.value })}
                  className="agri-input"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Moisture % (Optional)</label>
                <input
                  type="number"
                  min={0}
                  max={100}
                  step="0.1"
                  value={form.moisture}
                  onChange={(e) => setForm({ ...form, moisture: e.target.value })}
                  className="agri-input"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Soil Type (Optional)</label>
                <select
                  value={form.soil_type}
                  onChange={(e) => setForm({ ...form, soil_type: e.target.value })}
                  className="agri-input"
                >
                  <option value="">Select type</option>
                  <option value="Loamy">Loamy</option>
                  <option value="Clay">Clay</option>
                  <option value="Sandy">Sandy</option>
                  <option value="Silty">Silty</option>
                  <option value="Black Cotton">Black Cotton</option>
                  <option value="Alluvial">Alluvial</option>
                </select>
              </div>
            </div>

            {error && <div className="rounded-xl bg-rose-50 p-3 text-xs text-rose-700">{error}</div>}

            <button type="submit" disabled={loading} className="agri-btn-primary w-full py-3">
              {loading ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" /> Analyzing Soil...
                </>
              ) : (
                <>
                  <FlaskConical className="h-4 w-4" /> Analyze Soil Health
                </>
              )}
            </button>
          </form>

          <div className="lg:col-span-7 agri-card p-6">
            {!result ? (
              <div className="h-full min-h-[300px] flex flex-col items-center justify-center text-center text-slate-400">
                <FlaskConical className="h-12 w-12 text-slate-300 mb-3" />
                <p className="font-medium text-slate-600">Submit soil measurements</p>
                <p className="text-xs mt-1 max-w-sm">
                  View fertility status, pH interpretation, nutrient deficiencies, and improvement recommendations.
                </p>
              </div>
            ) : (
              <div className="space-y-5">
                <div className="flex flex-wrap items-start justify-between gap-4 border-b border-slate-100 pb-4">
                  <div>
                    <span className="inline-flex items-center gap-1.5 rounded-full bg-slate-100 px-3 py-1 text-[11px] font-semibold text-slate-700">
                      <Info className="h-3.5 w-3.5 text-agri-700" /> Rule-Based Agronomic Analysis
                    </span>
                    <h2 className="text-2xl font-bold text-slate-900 mt-2">{result.fertility_status}</h2>
                    <p className="text-sm text-slate-500">
                      Fertility Score: <strong>{result.fertility_score}/100</strong> · {result.ph_interpretation}
                    </p>
                  </div>
                  <button
                    onClick={() => reportApi.downloadPdf("soil", result.id)}
                    className="agri-btn-secondary text-xs"
                  >
                    <Download className="h-3.5 w-3.5" /> Export PDF
                  </button>
                </div>

                {/* Nutrient Status Grid */}
                <div className="grid sm:grid-cols-3 gap-3">
                  {Object.entries(result.nutrient_status).map(([name, info]) => (
                    <div key={name} className="rounded-xl border border-slate-100 p-3.5 bg-slate-50/70">
                      <div className="flex items-center justify-between">
                        <span className="capitalize text-xs font-bold text-slate-700">{name}</span>
                        <span className={`px-2 py-0.5 rounded-full text-[11px] font-semibold ${badgeColor(info.status)}`}>
                          {info.status}
                        </span>
                      </div>
                      <p className="text-lg font-bold text-slate-900 mt-1.5">
                        {info.value} <span className="text-xs font-normal text-slate-500">{info.unit}</span>
                      </p>
                      <p className="text-[11px] text-slate-400 mt-0.5">Optimal: {info.optimal_range}</p>
                    </div>
                  ))}
                </div>

                <div className="grid sm:grid-cols-2 gap-4">
                  <div className="rounded-xl bg-amber-50/70 p-4">
                    <h4 className="text-xs font-bold text-amber-900 mb-2">Deficiency Indicators</h4>
                    {result.deficiencies.length > 0 ? (
                      <ul className="space-y-1 text-xs text-amber-900 list-disc pl-4">
                        {result.deficiencies.map((d, i) => (
                          <li key={i}>{d}</li>
                        ))}
                      </ul>
                    ) : (
                      <p className="text-xs text-agri-800 font-medium">No major NPK or pH stress detected.</p>
                    )}
                    <h4 className="text-xs font-bold text-slate-800 mt-4 mb-1.5">Suitable Crops</h4>
                    <div className="flex flex-wrap gap-1.5">
                      {result.suitable_crops.map((c) => (
                        <span key={c} className="rounded-lg bg-white px-2.5 py-1 text-xs font-medium text-slate-700 border border-slate-200">
                          {c}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div className="rounded-xl bg-slate-50 p-4">
                    <h4 className="text-xs font-bold text-slate-800 mb-2">Improvement Recommendations</h4>
                    <ul className="space-y-1.5 text-xs text-slate-600 list-disc pl-4">
                      {result.recommendations.map((r, i) => (
                        <li key={i}>{r}</li>
                      ))}
                    </ul>
                  </div>
                </div>

                <p className="text-[11px] text-slate-400 border-t border-slate-100 pt-3">
                  {result.transparency_note}
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
};
