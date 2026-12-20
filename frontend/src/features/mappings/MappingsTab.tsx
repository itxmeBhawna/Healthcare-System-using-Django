import { useEffect, useState, type FormEvent } from 'react';

import { ApiError, apiRequest } from '../../api/client';
import type { Doctor, Patient, PatientDoctorMapping } from '../../api/types';
import { ErrorNotice, SuccessNotice } from '../../components/Feedback';

export default function MappingsTab() {
  const [patients, setPatients] = useState<Patient[]>([]);
  const [doctors, setDoctors] = useState<Doctor[]>([]);
  const [mappings, setMappings] = useState<PatientDoctorMapping[]>([]);
  const [patientMappings, setPatientMappings] = useState<
    PatientDoctorMapping[] | null
  >(null);
  const [patientId, setPatientId] = useState('');
  const [doctorId, setDoctorId] = useState('');
  const [viewPatientId, setViewPatientId] = useState('');
  const [error, setError] = useState<unknown>(null);
  const [success, setSuccess] = useState('');
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  async function loadData() {
    setError(null);
    setLoading(true);
    try {
      const [nextMappings, nextPatients, nextDoctors] = await Promise.all([
        apiRequest<PatientDoctorMapping[]>('/mappings/'),
        apiRequest<Patient[]>('/patients/'),
        apiRequest<Doctor[]>('/doctors/'),
      ]);
      setMappings(nextMappings);
      setPatients(nextPatients);
      setDoctors(nextDoctors);
    } catch (requestError) {
      setError(requestError);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadData();
  }, []);

  async function handleAssign(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setSuccess('');
    setSaving(true);
    try {
      await apiRequest<PatientDoctorMapping>('/mappings/', {
        method: 'POST',
        body: {
          patient_id: Number(patientId),
          doctor_id: Number(doctorId),
        },
      });
      setSuccess('Doctor assigned to patient.');
      await loadData();
      if (viewPatientId === patientId) {
        await loadPatientMappings(patientId);
      }
    } catch (requestError) {
      setError(requestError);
    } finally {
      setSaving(false);
    }
  }

  async function loadPatientMappings(id: string) {
    setError(null);
    setSuccess('');
    setViewPatientId(id);
    setPatientMappings(null);
    try {
      setPatientMappings(
        await apiRequest<PatientDoctorMapping[]>(`/mappings/${id}/`),
      );
    } catch (requestError) {
      setError(requestError);
    }
  }

  async function removeMapping(mapping: PatientDoctorMapping) {
    setError(null);
    setSuccess('');
    try {
      await apiRequest<void>(`/mappings/${mapping.id}/`, {
        method: 'DELETE',
      });
      setSuccess('Doctor unmapped from patient.');
      await loadData();
      if (viewPatientId) {
        await loadPatientMappings(viewPatientId);
      }
    } catch (requestError) {
      setError(requestError);
    }
  }

  const isConflict = error instanceof ApiError && error.status === 409;

  return (
    <section className="mapping-layout">
      <div className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Care team</p>
            <h2>Assign a doctor</h2>
          </div>
          <span className="icon-chip" aria-hidden="true">
            +
          </span>
        </div>
        <form className="form-stack" onSubmit={handleAssign}>
          <label>
            Patient
            <select
              required
              value={patientId}
              onChange={(event) => setPatientId(event.target.value)}
            >
              <option value="">Choose one of your patients</option>
              {patients.map((patient) => (
                <option value={patient.id} key={patient.id}>
                  {patient.full_name}
                </option>
              ))}
            </select>
          </label>
          <label>
            Doctor
            <select
              required
              value={doctorId}
              onChange={(event) => setDoctorId(event.target.value)}
            >
              <option value="">Choose a doctor</option>
              {doctors.map((doctor) => (
                <option value={doctor.id} key={doctor.id}>
                  {doctor.name} · {doctor.specialization}
                </option>
              ))}
            </select>
          </label>
          <ErrorNotice error={error} conflict={isConflict} />
          {success && <SuccessNotice>{success}</SuccessNotice>}
          <button
            className="button button-primary"
            disabled={saving || !patients.length || !doctors.length}
          >
            {saving ? 'Assigning…' : 'Assign doctor'}
          </button>
          {(!patients.length || !doctors.length) && !loading && (
            <p className="field-hint">
              Create at least one patient and one doctor before assigning.
            </p>
          )}
        </form>
      </div>

      <div className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Your patients</p>
            <h2>Current assignments</h2>
          </div>
          <button
            className="button button-quiet"
            type="button"
            onClick={() => void loadData()}
          >
            Refresh
          </button>
        </div>
        {loading ? (
          <p className="muted">Loading assignments…</p>
        ) : mappings.length === 0 ? (
          <p className="empty-state">No doctor assignments have been made.</p>
        ) : (
          <div className="record-list">
            {mappings.map((mapping) => {
              const patient = patients.find(
                (record) => record.id === mapping.patient,
              );
              return (
                <article className="record-card" key={mapping.id}>
                  <div className="record-main">
                    <div className="avatar avatar-mapping" aria-hidden="true">
                      ↔
                    </div>
                    <div>
                      <h3>{mapping.doctor.name}</h3>
                      <p className="muted">
                        {patient?.full_name ?? `Patient #${mapping.patient}`} ·{' '}
                        {mapping.doctor.specialization}
                      </p>
                    </div>
                  </div>
                  <button
                    className="button button-danger-quiet"
                    type="button"
                    onClick={() => void removeMapping(mapping)}
                    aria-label={`Unmap ${mapping.doctor.name}`}
                  >
                    Unmap
                  </button>
                </article>
              );
            })}
          </div>
        )}
      </div>

      <div className="panel panel-wide">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Patient view</p>
            <h2>Doctors for a patient</h2>
          </div>
        </div>
        <div className="inline-form">
          <label>
            Patient
            <select
              value={viewPatientId}
              onChange={(event) => {
                const id = event.target.value;
                setViewPatientId(id);
                setPatientMappings(null);
              }}
            >
              <option value="">Choose a patient</option>
              {patients.map((patient) => (
                <option value={patient.id} key={patient.id}>
                  {patient.full_name}
                </option>
              ))}
            </select>
          </label>
          <button
            className="button button-secondary"
            type="button"
            disabled={!viewPatientId}
            onClick={() => void loadPatientMappings(viewPatientId)}
          >
            View doctors
          </button>
        </div>
        {patientMappings && (
          <div className="doctor-chips">
            {patientMappings.length ? (
              patientMappings.map((mapping) => (
                <div className="doctor-chip" key={mapping.id}>
                  <span className="status-dot" />
                  <span>
                    <strong>{mapping.doctor.name}</strong>
                    <small>{mapping.doctor.specialization}</small>
                  </span>
                  <button
                    className="text-button"
                    type="button"
                    onClick={() => void removeMapping(mapping)}
                  >
                    Unmap
                  </button>
                </div>
              ))
            ) : (
              <p className="empty-state">No doctors are mapped to this patient.</p>
            )}
          </div>
        )}
      </div>
    </section>
  );
}
