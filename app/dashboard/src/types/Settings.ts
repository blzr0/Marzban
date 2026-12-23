export type SettingSource = "ui" | "env" | "default";

export type SettingType =
  | "text"
  | "multiline"
  | "url"
  | "interval"
  | "bool"
  | "choice"
  | "titles"
  | "stub_link";

export type SettingValue = string | boolean | string[];

export type Setting = {
  key: string;
  group: string;
  type: SettingType;
  value: SettingValue;
  source: SettingSource;
  reset_value: SettingValue;
  reset_source: Exclude<SettingSource, "ui">;
  max_length: number | null;
  choices: string[] | null;
};

export type SettingsWarning = {
  group: string;
  missing: string[];
};

export type SettingsResponse = {
  settings: Setting[];
  warnings: SettingsWarning[];
};
