export type SettingSource = "ui" | "env" | "default";

export type SettingType =
  | "text"
  | "multiline"
  | "url"
  | "interval"
  | "bool"
  | "choice"
  | "titles"
  | "stub_link"
  | "links"
  | "tags"
  | "auto_groups"
  | "protocols"
  | "duration";

export type ExtraLink = { link: string; enabled: boolean };
export type AutoGroup = { name: string; tags: string[] };

export type SettingValue =
  | string
  | boolean
  | string[]
  | ExtraLink[]
  | AutoGroup[];

export type LinkInfo = {
  valid: boolean;
  protocol: string;
  port: number | null;
  remark: string;
  address: string;
};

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
  meta: { links?: Record<string, LinkInfo> } | null;
};

export type SettingsWarning = {
  group: string;
  missing: string[];
};

export type SettingsResponse = {
  settings: Setting[];
  warnings: SettingsWarning[];
};

// a refused value: the server sends {code, message, params}, local checks the same
export type SettingErrorDetail = {
  code: string;
  message?: string;
  params?: Record<string, string | number>;
};
