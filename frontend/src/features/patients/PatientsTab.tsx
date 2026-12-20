import { useEffect, useState, type FormEvent } from 'react';

import { apiRequest } from '../../api/client';
import type { Patient, PatientGender } from '../../api/types';
import { ErrorNotice, SuccessNotice } from '../../components/Feedback';

interface PatientForm {
  full_name: string;
  date_of_birth: string;
  gender: PatientGender;
  phone: string;
  address: string;
  medical_notes: string;
}

const emptyForm: PatientForm = {
  full_name: '',
  date_of_birth: '',
  gender: 'prefer_not_to_say',
  phone: '',
  address: '',
  medical_notes: '',
};

const genderLabels: Record<PatientGender, string> = {
  female: 'Female',
  male: 'Male',
  other: 'Other',
  prefer_not_to_say: 'Prefer not to say',
};

export default function PatientsTab() {
  const [patients, setPatients] = useState<Patient[]>([]);
  const [form, setForm] = useState<PatientForm>(emptyForm);
  const [editing, setEditing] = useState<Patient | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [success, setSuccess] = useState('');
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  async function loadPatients() {
    setError(null);
    setLoading(true);
    try {
      setPatients(await apiRequest<Patient[]>('/patients/'));
    } catch (requestError) {
      setError(requestError);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadPatients();
  }, []);

  function updateForm<K extends keyof PatientForm>(
    field: K,
    value: PatientForm[K],
  ) {
    setForm((current) => ({ ...current, [field]: value }));
  }

  function beginEdit(patient: Patient) {
    setEditing(patient);
    setForm({
      full_name: patient.full_name,
      date_of_birth: patient.date_of_birth,
      gender: patient.gender,
      phone: patient.phone,
      address: patient.address,
      medical_notes: patient.medical_notes,
    });
    setSuccess('');
    setError(null);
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
        await apiRequest<Patient>(`/patients/${editing.id}/`, {
          method: 'PUT',
          body: form,
        });
        setSuccess('Patient updated.');
      } else {
        await apiRequest<Patient>('/patients/', {
          method: 'POST',
          body: form,
        });
        setSuccess('Patient created.');
      }
      cancelEdit();
      await loadPatients();
    } catch (requestError) {
      setError(requestError);
    } finally {
      setSaving(false);
    }
  }

  async function deletePatient(patient: Patient) {
    if (!window.confirm(`Delete ${patient.full_name}?`)) {
      return;
    }

    setError(null);
    setSuccess('');
    try {
      await apiRequest<void>(`/patients/${patient.id}/`, { method: 'DELETE' });
      setSuccess('Patient deleted.');
      if (editing?.id === patient.id) {
        cancelEdit();
      }
      await loadPatients();
    } catch (requestError) {
      setError(requestError);
    }
  }

  return (
    <section className="workspace-grid">
      <div className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Patient records</p>
            <h2>{editing ? 'Edit patient' : 'Add a patient'}</h2>
          </div>
          {editing && (
            <button className="button button-quiet" onClick={cancelEdit} type="button">
              Cancel
            </button>
          )}
        </div>
        <form className="form-stack" onSubmit={handleSubmit}>
          <label>
            Full name
            <input
              required
              value={form.full_name}
              onChange={(event) => updateForm('full_name', event.target.value)}
            />
          </label>
          <div className="form-row">
            <label>
              Date of birth
              <input
                type="date"
                required
                value={form.date_of_birth}
                onChange={(event) =>
                  updateForm('date_of_birth', event.target.value)
                }
              />
            </label>
            <label>
              Gender
              <select
                value={form.gender}
                onChange={(event) =>
                  updateForm('gender', event.target.value as PatientGender)
                }
              >
                {Object.entries(genderLabels).map(([value, label]) => (
                  <option value={value} key={value}>
                    {label}
                  </option>
                ))}
              </select>
            </label>
          </div>
          <label>
            Phone
            <input
              required
              value={form.phone}
              onChange={(event) => updateForm('phone', event.target.value)}
            />
          </label>
          <label>
            Address
            <textarea
              rows={2}
              value={form.address}
              onChange={(event) => updateForm('address', event.target.value)}
            />
          </label>
          <label>
            Medical notes
            <textarea
              rows={3}
              value={form.medical_notes}
              onChange={(event) =>
                updateForm('medical_notes', event.target.value)
              }
            />
          </label>
          <ErrorNotice error={error} />
          {success && <SuccessNotice>{success}</SuccessNotice>}
          <button className="button button-primary" disabled={saving}>
            {saving ? 'Saving…' : editing ? 'Save patient' : 'Create patient'}
          </button>
        </form>
      </div>

      <div className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Your records</p>
            <h2>Patients</h2>
          </div>
          <button
            className="button button-quiet"
            type="button"
            onClick={() => void loadPatients()}
          >
            Refresh
          </button>
        </div>
        {loading ? (
          <p className="muted">Loading patients…</p>
        ) : patients.length === 0 ? (
          <p className="empty-state">No patients yet. Create one to get started.</p>
        ) : (
          <div className="record-list">
            {patients.map((patient) => (
              <article className="record-card" key={patient.id}>
                <div className="record-main">
                  <div className="avatar avatar-patient">
                    {patient.full_name.charAt(0).toUpperCase()}
                  </div>
                  <div>
                    <h3>{patient.full_name}</h3>
                    <p className="muted">
                      Born {patient.date_of_birth} · {patient.phone}
                    </p>
                  </div>
                </div>
                <div className="record-actions">
                  <button
                    className="button button-quiet"
                    type="button"
                    onClick={() => beginEdit(patient)}
                  >
                    Edit
                  </button>
                  <button
                    className="button button-danger-quiet"
                    type="button"
                    onClick={() => void deletePatient(patient)}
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
