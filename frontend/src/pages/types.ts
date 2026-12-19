export type ExerciseItem = { id: string; display_name: string; mode: string };

export type MeProfile = {
  guest_ref: string;
  preferences: {
    locale: string;
    theme: string;
    units: string;
    display_name: string | null;
  };
};