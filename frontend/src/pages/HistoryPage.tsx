import React, { useEffect, useState } from "react";
import { Download, Search, Trash2 } from "lucide-react";
import { DashboardLayout } from "../components/Layout";
import { cropApi, diseaseApi, reportApi, soilApi } from "../services/api";
import type { CropRecommendation, DiseasePrediction, SoilAnalysis } from "../types";

type TabType = "disease" | "crop" | "soil";

export const HistoryPage: React.FC = () => {
  const [tab, setTab] = useState<TabType>("disease");
  const [search, setSearch] = useState("");
  const [diseaseList, setDiseaseList] = useState<DiseasePrediction[]>([]);
  const [cropList, setCropList] = useState<CropRecommendation[]>([]);
  const [soilList, setSoilList] = useState<SoilAnalysis[]>([]);
  const [loading, setLoading] = useState(false);

  const loadData = async (q?: string) => {
    setLoading(true);
    try {
      const [d, c, s] = await Promise.all([
        diseaseApi.history(q),
        cropApi.history(q),
        soilApi.history(q),
      ]);
      setDiseaseList(d);
      setCropList(c);
      setSoilList(s);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    loadData(search);
  };

  const handleDelete = async (type: TabType, id: number) => {
    if (type === "disease") {
      await diseaseApi.remove(id);
      setDiseaseList((prev) => prev.filter((x) => x.id !== id));
    } else if (type === "crop") {
      await cropApi.remove(id);
      setCropList((prev) => prev.filter((x) => x.id !== id));
    } else {
      await soilApi.remove(id);
      setSoilList((prev) => prev.filter((x) => x.id !== id));
    }
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">Prediction & Analysis History</h1>
            <p className="text-sm text-slate-500 mt-1">
              Search, inspect, delete, or export your private agricultural records as PDF.
            </p>
          </div>
          <form onSubmit={handleSearch} className="flex gap-2">
            <div className="relative">
              <Search className="h-4 w-4 text-slate-400 absolute left-3 top-3" />
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search crop, plant, disease..."
                className="agri-input pl-9 w-64"
              />
            </div>
            <button type="submit" className="agri-btn-primary">
              Filter
            </button>
          </form>
        </div>

        <div className="flex gap-2 border-b border-slate-200 pb-2">
          {[
            { id: "disease", label: `Plant Disease (${diseaseList.length})` },
            { id: "crop", label: `Crop Recommendations (${cropList.length})` },
            { id: "soil", label: `Soil Analyses (${soilList.length})` },
          ].map((t) => (
            <button
              key={t.id}
              onClick={() => setTab(t.id as TabType)}
              className={`px-4 py-2 rounded-xl text-sm font-semibold transition ${
                tab === t.id
                  ? "bg-agri-700 text-white"
                  : "text-slate-600 hover:bg-slate-100"
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>

        {loading ? (
          <div className="agri-card p-8 text-center text-sm text-slate-500">Loading history...</div>
        ) : (
          <div className="agri-card overflow-hidden">
            {tab === "disease" && (
              <div className="divide-y divide-slate-100">
                {diseaseList.length === 0 ? (
                  <p className="p-8 text-center text-sm text-slate-500">No disease predictions found.</p>
                ) : (
                  diseaseList.map((item) => (
                    <div key={item.id} className="p-4 flex flex-wrap items-center justify-between gap-4">
                      <div>
                        <p className="font-semibold text-slate-900">
                          {item.plant_name} — {item.disease_name}
                        </p>
                        <p className="text-xs text-slate-500">
                          {item.image_filename} · Confidence: {(item.confidence * 100).toFixed(1)}% ·{" "}
                          {new Date(item.created_at).toLocaleString()}
                        </p>
                      </div>
                      <div className="flex items-center gap-2">
                        <button
                          onClick={() => reportApi.downloadPdf("disease", item.id)}
                          className="agri-btn-secondary text-xs py-1.5 px-3"
                        >
                          <Download className="h-3.5 w-3.5" /> PDF
                        </button>
                        <button
                          onClick={() => handleDelete("disease", item.id)}
                          className="p-2 rounded-xl text-rose-600 hover:bg-rose-50"
                          title="Delete record"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </div>
                    </div>
                  ))
                )}
              </div>
            )}

            {tab === "crop" && (
              <div className="divide-y divide-slate-100">
                {cropList.length === 0 ? (
                  <p className="p-8 text-center text-sm text-slate-500">No crop recommendations found.</p>
                ) : (
                  cropList.map((item) => (
                    <div key={item.id} className="p-4 flex flex-wrap items-center justify-between gap-4">
                      <div>
                        <p className="font-semibold text-slate-900">
                          Recommended: {item.recommended_crop} ({(item.confidence * 100).toFixed(1)}%)
                        </p>
                        <p className="text-xs text-slate-500">
                          N:{item.nitrogen} P:{item.phosphorus} K:{item.potassium} · pH {item.ph} ·{" "}
                          {item.temperature}°C · {new Date(item.created_at).toLocaleString()}
                        </p>
                      </div>
                      <div className="flex items-center gap-2">
                        <button
                          onClick={() => reportApi.downloadPdf("crop", item.id)}
                          className="agri-btn-secondary text-xs py-1.5 px-3"
                        >
                          <Download className="h-3.5 w-3.5" /> PDF
                        </button>
                        <button
                          onClick={() => handleDelete("crop", item.id)}
                          className="p-2 rounded-xl text-rose-600 hover:bg-rose-50"
                          title="Delete record"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </div>
                    </div>
                  ))
                )}
              </div>
            )}

            {tab === "soil" && (
              <div className="divide-y divide-slate-100">
                {soilList.length === 0 ? (
                  <p className="p-8 text-center text-sm text-slate-500">No soil analyses found.</p>
                ) : (
                  soilList.map((item) => (
                    <div key={item.id} className="p-4 flex flex-wrap items-center justify-between gap-4">
                      <div>
                        <p className="font-semibold text-slate-900">
                          {item.fertility_status} (Score: {item.fertility_score}/100)
                        </p>
                        <p className="text-xs text-slate-500">
                          N:{item.nitrogen} P:{item.phosphorus} K:{item.potassium} · pH {item.ph} ·{" "}
                          {new Date(item.created_at).toLocaleString()}
                        </p>
                      </div>
                      <div className="flex items-center gap-2">
                        <button
                          onClick={() => reportApi.downloadPdf("soil", item.id)}
                          className="agri-btn-secondary text-xs py-1.5 px-3"
                        >
                          <Download className="h-3.5 w-3.5" /> PDF
                        </button>
                        <button
                          onClick={() => handleDelete("soil", item.id)}
                          className="p-2 rounded-xl text-rose-600 hover:bg-rose-50"
                          title="Delete record"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </div>
                    </div>
                  ))
                )}
              </div>
            )}
          </div>
        )}
      </div>
    </DashboardLayout>
  );
};
