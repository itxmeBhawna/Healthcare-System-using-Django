export interface ApiErrorEnvelope {
  error: {
    code: string;
    message: string;
    details: unknown;
  };
}

export interface AuthTokens {
  access: string;
  refresh: string;
}

export type UserRole = 'user' | 'admin';

export interface AuthenticatedUser {
  id: number;
  name: string;
  email: string;
  role: UserRole;
}

export interface LoginResponse extends AuthTokens {
  user: AuthenticatedUser;
}

export interface RegisteredUser {
  id: number;
  name: string;
  email: string;
  role: UserRole;
}

export type PatientGender =
  | 'female'
  | 'male'
  | 'other'
  | 'prefer_not_to_say';

export interface Patient {
  id: number;
  created_by: number;
  full_name: string;
  date_of_birth: string;
  gender: PatientGender;
  phone: string;
  address: string;
  medical_notes: string;
  created_at: string;
  updated_at: string;
}

export interface Doctor {
  id: number;
  name: string;
  specialization: string;
  license_number: string;
  phone: string;
  email: string;
  created_by: number | null;
  created_at: string;
  updated_at: string;
}

export interface PatientDoctorMapping {
  id: number;
  patient: number;
  doctor: Doctor;
  created_by: number | null;
  created_at: string;
}
