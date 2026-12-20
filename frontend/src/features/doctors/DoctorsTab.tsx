import { useEffect, useState, type FormEvent } from 'react';

import { apiRequest } from '../../api/client';
import type { Doctor } from '../../api/types';
import { ErrorNotice, SuccessNotice } from '../../components/Feedback';

interface DoctorForm {
  name: string;
  specialization: string;
  license_number: string;
  phone: string;
  email: string;
}

const emptyForm: DoctorForm = {
  name: '',
  specialization: '',
  license_number: '',
  phone: '',
  email: '',
};

export default function DoctorsTab() {
  const [doctors, setDoctors] = useState<Doctor[]>([]);
  const [form, setForm] = useState<DoctorForm>(emptyForm);
  const [editing, setEditing] = useState<Doctor | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [success, setSuccess] = useState('');
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  async function loadDoctors() {
    setError(null);
    setLoading(true);
    try {
      setDoctors(await apiRequest<Doctor[]>('/doctors/'));
    } catch (requestError) {
      setError(requestError);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadDoctors();
  }, []);

  function updateForm<K extends keyof DoctorForm>(
    field: K,
    value: DoctorForm[K],
  ) {
    setForm((current) => ({ ...current, [field]: value }));
  }

  function beginEdit(doctor: Doctor) {
    setEditing(doctor);
    setForm({
      name: doctor.name,
      specialization: doctor.specialization,
      license_number: doctor.license_number,
      phone: doctor.phone,
      email: doctor.email,
    });
    setError(null);
    setSuccess('');
  }

  function cancelEdit() {
    setEditing(null);
    setForm(emptyForm);
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setSuccess('');
    setSaving(true);
    try {
      if (editing) {
        await apiRequest<Doctor>(`/doctors/${editing.id}/`, {
          method: 'PUT',
          body: form,
        });
        setSuccess('Doctor updated.');
      } else {
        await apiRequest<Doctor>('/doctors/', {
          method: 'POST',
          body: form,
        });
        setSuccess('Doctor created.');
      }
      cancelEdit();
      await loadDoctors();
    } catch (requestError) {
      setError(requestError);
    } finally {
      setSaving(false);
    }
  }

  async function deleteDoctor(doctor: Doctor) {
    if (!window.confirm(`Delete ${doctor.name}?`)) {
      return;
    }

    setError(null);
    setSuccess('');
    try {
      await apiRequest<void>(`/doctors/${doctor.id}/`, { method: 'DELETE' });
      setSuccess('Doctor deleted.');
      if (editing?.id === doctor.id) {
        cancelEdit();
      }
      await loadDoctors();
    } catch (requestError) {
      setError(requestError);
    }
  }

  return (
    <section className="workspace-grid">
      <div className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Provider directory</p>
            <h2>{editing ? 'Edit doctor' : 'Add a doctor'}</h2>
          </div>
          {editing && (
            <button className="button button-quiet" onClick={cancelEdit} type="button">
              Cancel
            </button>
          )}
        </div>
        <form className="form-stack" onSubmit={handleSubmit}>
          <label>
            Name
            <input
              required
              value={form.name}
              onChange={(event) => updateForm('name', event.target.value)}
            />
          </label>
          <label>
            Specialization
            <input
              required
              value={form.specialization}
              onChange={(event) =>
                updateForm('specialization', event.target.value)
              }
            />
          </label>
          <label>
            License number
            <input
              required
              value={form.license_number}
              onChange={(event) =>
                updateForm('license_number', event.target.value)
              }
            />
          </label>
          <div className="form-row">
            <label>
              Phone
              <input
                required
                value={form.phone}
                onChange={(event) => updateForm('phone', event.target.value)}
              />
            </label>
            <label>
              Email <span className="muted">(optional)</span>
              <input
                type="email"
                value={form.email}
                onChange={(event) => updateForm('email', event.target.value)}
              />
            </label>
          </div>
          <ErrorNotice error={error} />
          {success && <SuccessNotice>{success}</SuccessNotice>}
          <button className="button button-primary" disabled={saving}>
            {saving ? 'Saving…' : editing ? 'Save doctor' : 'Create doctor'}
          </button>
        </form>
      </div>

      <div className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Available providers</p>
            <h2>Doctors</h2>
          </div>
          <button
            className="button button-quiet"
            type="button"
            onClick={() => void loadDoctors()}
          >
            Refresh
          </button>
        </div>
        {loading ? (
          <p className="muted">Loading doctors…</p>
        ) : doctors.length === 0 ? (
          <p className="empty-state">No doctors in the directory yet.</p>
        ) : (
          <div className="record-list">
            {doctors.map((doctor) => (
              <article className="record-card" key={doctor.id}>
                <div className="record-main">
                  <div className="avatar avatar-doctor">
                    {doctor.name.replace(/^Dr\.?\s*/i, '').charAt(0).toUpperCase()}
                  </div>
                  <div>
                    <h3>{doctor.name}</h3>
                    <p className="muted">
                      {doctor.specialization} · License {doctor.license_number}
                    </p>
                  </div>
                </div>
                <div className="record-actions">
                  <button
                    className="button button-quiet"
                    type="button"
                    onClick={() => beginEdit(doctor)}
                  >
                    Edit
                  </button>
                  <button
                    className="button button-danger-quiet"
                    type="button"
                    onClick={() => void deleteDoctor(doctor)}
                  >
                    Delete
                  </button>
                </div>
              </article>
            ))}
          </div>
        )}
      </div>
    </section>
  );
}
