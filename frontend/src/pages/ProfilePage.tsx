import React, { useState } from "react";
import { CheckCircle2, Save, User as UserIcon } from "lucide-react";
import { DashboardLayout } from "../components/Layout";
import { useAuth } from "../context/AuthContext";
import { userApi } from "../services/api";

export const ProfilePage: React.FC = () => {
  const { user, refreshUser } = useAuth();
  const [fullName, setFullName] = useState(user?.full_name || "");
  const [phone, setPhone] = useState(user?.profile?.phone || "");
  const [location, setLocation] = useState(user?.profile?.location || "");
  const [farmSize, setFarmSize] = useState(
    user?.profile?.farm_size_acres != null ? String(user.profile.farm_size_acres) : ""
  );
  const [primaryCrops, setPrimaryCrops] = useState(user?.profile?.primary_crops || "");
  const [soilType, setSoilType] = useState(user?.profile?.soil_type || "");
  const [bio, setBio] = useState(user?.profile?.bio || "");
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setSaved(false);
    try {
      await userApi.updateProfile({
        full_name: fullName,
        phone: phone || null,
        location: location || null,
        farm_size_acres: farmSize ? Number(farmSize) : null,
        primary_crops: primaryCrops || null,
        soil_type: soilType || null,
        bio: bio || null,
      });
      await refreshUser();
      setSaved(true);
    } finally {
      setSaving(false);
    }
  };

  return (
    <DashboardLayout>
      <div className="max-w-3xl space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Farmer Profile</h1>
          <p className="text-sm text-slate-500 mt-1">
            Manage your farm details, default weather location, and primary crop preferences.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="agri-card p-6 space-y-5">
          <div className="flex items-center gap-4 border-b border-slate-100 pb-4">
            <div className="h-14 w-14 rounded-2xl bg-agri-100 text-agri-800 flex items-center justify-center">
              <UserIcon className="h-7 w-7" />
            </div>
            <div>
              <p className="font-bold text-slate-900">{user?.full_name}</p>
              <p className="text-xs text-slate-500">{user?.email}</p>
            </div>
          </div>

          {saved && (
            <div className="flex items-center gap-2 rounded-xl bg-agri-50 border border-agri-200 p-3 text-sm text-agri-800">
              <CheckCircle2 className="h-4 w-4" />
              Profile updated successfully.
            </div>
          )}

          <div className="grid sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Full Name</label>
              <input
                type="text"
                required
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className="agri-input"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Phone</label>
              <input
                type="text"
                value={phone}
                onChange={(e) => setPhone(e.target.value)}
                placeholder="+91 98765 43210"
                className="agri-input"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Default Location</label>
              <input
                type="text"
                value={location}
                onChange={(e) => setLocation(e.target.value)}
                placeholder="Pune,IN"
                className="agri-input"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Farm Size (Acres)</label>
              <input
                type="number"
                step="0.1"
                min="0"
                value={farmSize}
                onChange={(e) => setFarmSize(e.target.value)}
                className="agri-input"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Primary Crops</label>
              <input
                type="text"
                value={primaryCrops}
                onChange={(e) => setPrimaryCrops(e.target.value)}
                placeholder="Tomato, Rice, Wheat"
                className="agri-input"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Dominant Soil Type</label>
              <input
                type="text"
                value={soilType}
                onChange={(e) => setSoilType(e.target.value)}
                placeholder="Loamy / Black Cotton"
                className="agri-input"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Farm Notes / Bio</label>
            <textarea
              rows={3}
              value={bio}
              onChange={(e) => setBio(e.target.value)}
              className="agri-input"
              placeholder="Optional notes about your farm or irrigation setup..."
            />
          </div>

          <button type="submit" disabled={saving} className="agri-btn-primary">
            <Save className="h-4 w-4" />
            {saving ? "Saving..." : "Save Profile"}
          </button>
        </form>
      </div>
    </DashboardLayout>
  );
};
