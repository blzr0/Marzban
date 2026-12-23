import {
  Alert,
  AlertDescription,
  AlertIcon,
  Badge,
  Box,
  Button,
  ButtonGroup,
  chakra,
  Checkbox,
  Code,
  Flex,
  FormControl,
  FormErrorMessage,
  FormHelperText,
  FormLabel,
  HStack,
  Input,
  Modal,
  ModalBody,
  ModalCloseButton,
  ModalContent,
  ModalFooter,
  ModalHeader,
  ModalOverlay,
  Radio,
  RadioGroup,
  Select,
  Spinner,
  Stack,
  Switch,
  Tab,
  TabList,
  TabPanel,
  TabPanels,
  Tabs,
  Text,
  Textarea,
  Tooltip,
  useBreakpointValue,
  useColorMode,
  useToast,
  VStack,
  Wrap,
  WrapItem,
} from "@chakra-ui/react";
import {
  AdjustmentsHorizontalIcon,
  ArrowUturnLeftIcon,
} from "@heroicons/react/24/outline";
import { fetchInbounds, useDashboard } from "contexts/DashboardContext";
import { FC, useEffect, useMemo, useState } from "react";
import { useTranslation } from "react-i18next";
import { fetch } from "service/http";
import {
  AutoGroup,
  ExtraLink,
  LinkInfo,
  Setting,
  SettingErrorDetail,
  SettingsResponse,
  SettingValue,
} from "types/Settings";
import { Icon } from "./Icon";
import { useSettingsColors } from "./SettingsColors";
import { SettingsAutoEditor, TagPicker, Warning } from "./SettingsAutoEditor";
import { SettingsLinksEditor } from "./SettingsLinksEditor";

const SettingsIcon = chakra(AdjustmentsHorizontalIcon, {
  baseStyle: {
    w: 5,
    h: 5,
  },
});
const ResetIcon = chakra(ArrowUturnLeftIcon, {
  baseStyle: {
    w: 3.5,
    h: 3.5,
  },
});

// tab -> the registry groups it shows; the stub tab switches between its three
const TABS: { id: string; groups: string[] }[] = [
  { id: "panel", groups: ["panel"] },
  { id: "subscription", groups: ["subscription"] },
  { id: "stubs", groups: ["expired_sub", "deleted_sub", "revoked_sub"] },
  { id: "client_formats", groups: ["client_formats"] },
  { id: "extra_sub", groups: ["extra_sub"] },
  { id: "auto_server", groups: ["auto_server"] },
];
const STUB_GROUPS = TABS[2].groups;

const SOURCE_COLORS = { ui: "blue", env: "green", default: "gray" };
const LIST_TYPES = ["links", "tags", "auto_groups", "protocols"];
const DURATION_RE = /^[1-9]\d*[smh]$/;

// what the inputs hold: titles one per line, lists as their API structure
type FormValue = any;
type Draft = Record<string, FormValue>;
type Errors = Record<string, SettingErrorDetail>;
type Mark = "error" | "warning" | "dirty" | null;

const MARK_COLORS = { error: "red.400", warning: "yellow.400", dirty: "orange.300" };

const toForm = (setting: Setting, value: SettingValue = setting.value): FormValue => {
  if (setting.type === "titles") return (value as string[]).join("\n");
  if (LIST_TYPES.includes(setting.type)) return JSON.parse(JSON.stringify(value));
  return value;
};

const fromForm = (setting: Setting, value: FormValue): SettingValue => {
  if (setting.type === "titles")
    return String(value)
      .split("\n")
      .map((line) => line.trim())
      .filter(Boolean);
  if (setting.type === "interval") {
    const text = String(value).trim();
    return /^\d+$/.test(text) ? text : String(value);
  }
  if (setting.type === "auto_groups")
    return (value as AutoGroup[]).map((g) => ({ name: g.name.trim(), tags: g.tags }));
  if (setting.type === "duration") return String(value).trim();
  return value;
};

const sameValue = (a: SettingValue, b: SettingValue) =>
  JSON.stringify(a) === JSON.stringify(b);

const isFieldDirty = (setting: Setting, draft: Draft) =>
  setting.key in draft &&
  !sameValue(fromForm(setting, draft[setting.key]), fromForm(setting, toForm(setting)));

// API value for a save: intervals go as numbers once they look like one
const toPayload = (setting: Setting, value: FormValue) => {
  const parsed = fromForm(setting, value);
  return setting.type === "interval" && /^\d+$/.test(String(parsed))
    ? Number(parsed)
    : parsed;
};

const draftFrom = (settings: Setting[]): Draft =>
  Object.fromEntries(settings.map((s) => [s.key, toForm(s)]));

const linkInfoFrom = (settings: Setting[]): Record<string, LinkInfo> =>
  Object.assign({}, ...settings.map((s) => s.meta?.links || {}));

// the server writes the title into the page; read it back from there so the
// tab matches what a reload would show, including a hand-edited page
const refreshDocumentTitle = () =>
  window
    .fetch(window.location.pathname, { cache: "no-store" })
    .then((res) => res.text())
    .then((html) => {
      const title = new DOMParser().parseFromString(html, "text/html").title;
      if (title) document.title = title;
    })
    .catch(() => {});

export const PanelSettingsModal: FC = () => {
  const { isEditingSettings, onEditingSettings, inbounds } = useDashboard();
  const { t } = useTranslation();
  const toast = useToast();
  const { colorMode } = useColorMode();
  const modalSize = useBreakpointValue({ base: "full", md: "4xl" });
  const colors = useSettingsColors();

  const [data, setData] = useState<SettingsResponse | null>(null);
  const [draft, setDraft] = useState<Draft>({});
  const [errors, setErrors] = useState<Errors>({});
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [resetting, setResetting] = useState<string | null>(null);
  const [tabIndex, setTabIndex] = useState(0);
  const [stubGroup, setStubGroup] = useState(STUB_GROUPS[0]);
  const [confirmClose, setConfirmClose] = useState(false);
  const [linkInfo, setLinkInfo] = useState<Record<string, LinkInfo>>({});
  const [linksEditing, setLinksEditing] = useState(false);
  // "selected" with no tag ticked yet is a state of its own, not "everyone"
  const [recipientsMode, setRecipientsMode] = useState<"all" | "selected">("all");
  const [hostCounts, setHostCounts] = useState<Record<string, number> | null>(null);

  const byKey = useMemo(
    () => Object.fromEntries((data?.settings || []).map((s) => [s.key, s])),
    [data]
  );
  const dirtyKeys = useMemo(
    () => (data?.settings || []).filter((s) => isFieldDirty(s, draft)).map((s) => s.key),
    [data, draft]
  );
  const stubWarnings = useMemo(
    () => Object.fromEntries((data?.warnings || []).map((w) => [w.group, w.missing])),
    [data]
  );
  const inboundTags = useMemo(
    () => Array.from(inbounds.values()).flat().map((inbound) => inbound.tag),
    [inbounds]
  );

  const resetLocalState = (res: SettingsResponse) => {
    const required = res.settings.find((s) => s.key === "EXTRA_SUB_REQUIRED_INBOUND");
    setRecipientsMode(required && (required.value as string[]).length ? "selected" : "all");
    setLinkInfo((prev) => ({ ...prev, ...linkInfoFrom(res.settings) }));
  };

  const load = () => {
    setLoading(true);
    fetch<SettingsResponse>("/settings")
      .then((res) => {
        setData(res);
        setDraft(draftFrom(res.settings));
        setErrors({});
        setLinkInfo({});
        resetLocalState(res);
      })
      .catch(() =>
        toast({ title: t("settings.loadError"), status: "error", isClosable: true, position: "top", duration: 3000 })
      )
      .finally(() => setLoading(false));
    // active hosts per inbound tell how many servers an AUTO profile gets
    fetch<Record<string, { is_disabled?: boolean | null }[]>>("/hosts")
      .then((hosts) =>
        setHostCounts(
          Object.fromEntries(
            Object.entries(hosts).map(([tag, list]) => [tag, list.filter((h) => !h.is_disabled).length])
          )
        )
      )
      .catch(() => setHostCounts(null));
    if (inbounds.size === 0) fetchInbounds();
  };

  useEffect(() => {
    if (isEditingSettings) {
      setTabIndex(0);
      setStubGroup(STUB_GROUPS[0]);
      setConfirmClose(false);
      setHostCounts(null);
      load();
    }
  }, [isEditingSettings]);

  // a reload or a closed tab would drop unsaved edits too
  useEffect(() => {
    if (!isEditingSettings || dirtyKeys.length === 0) return;
    const onBeforeUnload = (e: BeforeUnloadEvent) => {
      e.preventDefault();
      e.returnValue = "";
    };
    window.addEventListener("beforeunload", onBeforeUnload);
    return () => window.removeEventListener("beforeunload", onBeforeUnload);
  }, [isEditingSettings, dirtyKeys.length]);

  const close = () => {
    setConfirmClose(false);
    onEditingSettings(false);
  };
  const requestClose = () => {
    if (dirtyKeys.length > 0 || linksEditing) setConfirmClose(true);
    else close();
  };

  const clearError = (key: string) =>
    setErrors((e) => {
      const { [key]: _, ...rest } = e;
      return rest;
    });

  const setField = (key: string, value: FormValue) => {
    setDraft((d) => ({ ...d, [key]: value }));
    if (errors[key]) clearError(key);
  };

  const fieldLabel = (key: string) => t(`settings.field.${key}`);

  const errorText = (detail: SettingErrorDetail | string) =>
    typeof detail === "string"
      ? detail
      : t(`settings.error.${detail.code}`, { ...(detail.params || {}), defaultValue: detail.message || detail.code });

  // obvious mistakes are caught before the request; the server checks everything again
  const localErrors = (): Errors => {
    const found: Errors = {};
    for (const key of dirtyKeys) {
      const setting = byKey[key];
      const value = draft[key];
      if (setting.type === "titles" && String(value).split("\n").some((line) => line.includes("|")))
        found[key] = { code: "pipe" };
      if (setting.type === "interval" && !/^\s*[1-9]\d*\s*$/.test(String(value)))
        found[key] = { code: "interval" };
      if (setting.type === "duration" && !DURATION_RE.test(String(value).trim()))
        found[key] = { code: "duration" };
      if (key === "DASHBOARD_TITLE" && !String(value).trim()) found[key] = { code: "required" };
    }
    if (linksEditing) found.EXTRA_SUB_LINKS = { code: "link_editing" };
    if (recipientsMode === "selected" && (draft.EXTRA_SUB_REQUIRED_INBOUND || []).length === 0)
      found.EXTRA_SUB_REQUIRED_INBOUND = { code: "recipients_empty" };
    const groups: AutoGroup[] = draft.AUTO_SERVER_GROUPS || [];
    const names = groups.map((g) => g.name.trim());
    groups.forEach((group, i) => {
      if (found.AUTO_SERVER_GROUPS) return;
      if (!names[i]) found.AUTO_SERVER_GROUPS = { code: "group_name_empty", params: { index: i + 1 } };
      else if (names.indexOf(names[i]) !== i)
        found.AUTO_SERVER_GROUPS = { code: "group_name_taken", params: { name: names[i] } };
      else if (group.tags.length === 0)
        found.AUTO_SERVER_GROUPS = { code: "group_no_tags", params: { index: i + 1 } };
    });
    const allRemark = String(draft.AUTO_SERVER_ALL_REMARK || "").trim();
    if (allRemark && names.includes(allRemark))
      found.AUTO_SERVER_ALL_REMARK = { code: "auto_name_taken", params: { name: allRemark } };
    return found;
  };

  const tabOfKey = (key: string) => TABS.findIndex((tab) => tab.groups.includes(byKey[key]?.group));

  const showErrors = (found: Errors) => {
    setErrors(found);
    const first = Object.keys(found)[0];
    if (first && byKey[first]) {
      setTabIndex(tabOfKey(first));
      if (STUB_GROUPS.includes(byKey[first].group)) setStubGroup(byKey[first].group);
    }
    toast({ title: t("settings.fixErrors"), status: "error", isClosable: true, position: "top", duration: 3000 });
  };

  const afterChange = (res: SettingsResponse, keys: string[], keepDraft: Draft) => {
    setData(res);
    setDraft({ ...draftFrom(res.settings), ...keepDraft });
    resetLocalState(res);
    if (keys.includes("DASHBOARD_TITLE")) refreshDocumentTitle();
  };

  const save = () => {
    const found = localErrors();
    if (Object.keys(found).length) return showErrors(found);
    const values = Object.fromEntries(dirtyKeys.map((key) => [key, toPayload(byKey[key], draft[key])]));
    setSaving(true);
    fetch<SettingsResponse>("/settings", { method: "PUT", body: { values } })
      .then((res) => {
        afterChange(res, dirtyKeys, {});
        setErrors({});
        toast({ title: t("settings.saved"), status: "success", isClosable: true, position: "top", duration: 3000 });
      })
      .catch((e) => {
        const detail = e?.response?._data?.detail;
        if (detail && typeof detail === "object") showErrors(detail);
        else toast({ title: t("settings.saveError"), status: "error", isClosable: true, position: "top", duration: 3000 });
      })
      .finally(() => setSaving(false));
  };

  const reset = (key: string) => {
    setResetting(key);
    fetch<SettingsResponse>(`/settings/${key}`, { method: "DELETE" })
      .then((res) => {
        // other unsaved edits survive a reset
        const keep = Object.fromEntries(
          dirtyKeys.filter((k) => k !== key).map((k) => [k, draft[k]])
        );
        afterChange(res, [key], keep);
        clearError(key);
      })
      .catch((e) => {
        const detail = e?.response?._data?.detail;
        if (detail && typeof detail === "object") setErrors((prev) => ({ ...prev, ...detail }));
        else toast({ title: t("settings.saveError"), status: "error", isClosable: true, position: "top", duration: 3000 });
      })
      .finally(() => setResetting(null));
  };

  const displayValue = (setting: Setting, value: SettingValue) => {
    if (typeof value === "boolean") return value ? t("settings.on") : t("settings.off");
    if (Array.isArray(value)) {
      if (!value.length) return t("settings.empty");
      if (setting.type === "links") return t("settings.links.count", { count: value.length });
      if (setting.type === "auto_groups") return (value as AutoGroup[]).map((g) => g.name).join(", ");
      return (value as string[]).join(setting.type === "titles" ? " | " : ", ");
    }
    return value === "" ? t("settings.empty") : value;
  };

  // warnings that don't block a save, per registry group
  const groupWarnings = (group: string): string[] => {
    const found: string[] = [];
    if (stubWarnings[group])
      found.push(t("settings.stubIncomplete", { fields: stubWarnings[group].map(fieldLabel).join(", ") }));
    if (group === "extra_sub" && draft.EXTRA_SUB_LINKS) {
      if ((draft.EXTRA_SUB_LINKS as ExtraLink[]).some((l) => linkInfo[l.link] && !linkInfo[l.link].valid))
        found.push(t("settings.links.invalidEnvNote"));
      if (inboundTags.length && (draft.EXTRA_SUB_REQUIRED_INBOUND || []).some((tag: string) => !inboundTags.includes(tag)))
        found.push(t("settings.tagMissingShort"));
    }
    if (group === "auto_server" && draft.AUTO_SERVER_GROUPS) {
      const groups: AutoGroup[] = draft.AUTO_SERVER_GROUPS;
      if (inboundTags.length && groups.some((g) => g.tags.some((tag) => !inboundTags.includes(tag))))
        found.push(t("settings.tagMissingShort"));
      if (hostCounts && groups.some((g) => g.tags.length && g.tags.reduce((n, tag) => n + (hostCounts[tag] || 0), 0) < 2))
        found.push(t("settings.auto.tooFewServersShort"));
    }
    return found;
  };

  const groupMark = (groups: string[]): Mark => {
    const keys = (data?.settings || []).filter((s) => groups.includes(s.group)).map((s) => s.key);
    if (keys.some((key) => errors[key])) return "error";
    if (groups.some((g) => groupWarnings(g).length)) return "warning";
    if (keys.some((key) => dirtyKeys.includes(key))) return "dirty";
    return null;
  };

  const MarkDot: FC<{ mark: Mark }> = ({ mark }) =>
    mark ? (
      <Box as="span" ml={1.5} w={2} h={2} rounded="full" display="inline-block" flexShrink={0}
        bg={MARK_COLORS[mark]} title={t(`settings.mark.${mark}`)} />
    ) : null;

  const optionStyle = {
    option: { backgroundColor: colorMode === "dark" ? "#222C3B" : "white" },
  };

  const errorIndex = (key: string) => {
    const index = errors[key]?.params?.index;
    return typeof index === "number" ? index : undefined;
  };

  const renderInput = (setting: Setting) => {
    const value = draft[setting.key];
    const common = {
      size: "sm" as const,
      borderRadius: "6px",
    };
    switch (setting.type) {
      case "bool":
        return (
          <Switch
            isChecked={Boolean(value)}
            onChange={(e) => setField(setting.key, e.target.checked)}
          />
        );
      case "choice": {
        const choices = setting.choices || [];
        const current = String(value);
        return (
          <Select
            {...common}
            value={current}
            onChange={(e) => setField(setting.key, e.target.value)}
            sx={optionStyle}
          >
            {!choices.includes(current) && <option value={current}>{current}</option>}
            {choices.map((choice) => (
              <option key={choice} value={choice}>
                {choice || t("settings.xhttpNoOverride")}
              </option>
            ))}
          </Select>
        );
      }
      case "titles":
      case "multiline":
        return (
          <Textarea
            {...common}
            rows={setting.type === "titles" ? 4 : 3}
            value={String(value)}
            onChange={(e) => setField(setting.key, e.target.value)}
            placeholder={setting.type === "titles" ? t("settings.titlesPlaceholder") : undefined}
          />
        );
      case "interval":
      case "duration":
        return (
          <Input
            {...common}
            maxW="140px"
            type={setting.type === "interval" ? "number" : "text"}
            min={setting.type === "interval" ? 1 : undefined}
            inputMode={setting.type === "interval" ? "numeric" : undefined}
            placeholder={setting.type === "duration" ? "1m" : undefined}
            value={String(value)}
            onChange={(e) => setField(setting.key, e.target.value)}
          />
        );
      case "links":
        return (
          <SettingsLinksEditor
            value={value}
            info={linkInfo}
            onChange={(next) => setField(setting.key, next)}
            onInfo={(link, info) => setLinkInfo((prev) => ({ ...prev, [link]: info }))}
            onEditingChange={(editing) => {
              setLinksEditing(editing);
              if (!editing && errors[setting.key]?.code === "link_editing") clearError(setting.key);
            }}
            errorIndex={errorIndex(setting.key)}
          />
        );
      case "tags":
        return (
          <VStack align="stretch" spacing={2}>
            <RadioGroup
              size="sm"
              value={recipientsMode}
              onChange={(mode: "all" | "selected") => {
                setRecipientsMode(mode);
                if (mode === "all") setField(setting.key, []);
                else clearError(setting.key);
              }}
            >
              <Stack direction={{ base: "column", md: "row" }} spacing={{ base: 1, md: 4 }}>
                <Radio value="all">{t("settings.recipients.all")}</Radio>
                <Radio value="selected">{t("settings.recipients.selected")}</Radio>
              </Stack>
            </RadioGroup>
            {recipientsMode === "selected" && (
              <Box pl={{ base: 0, md: 6 }}>
                <TagPicker tags={inboundTags} value={value} onChange={(next) => setField(setting.key, next)} />
              </Box>
            )}
          </VStack>
        );
      case "auto_groups":
        return (
          <SettingsAutoEditor
            value={value}
            tags={inboundTags}
            hostCounts={hostCounts}
            onChange={(next) => setField(setting.key, next)}
            errorIndex={errorIndex(setting.key)}
          />
        );
      case "protocols": {
        const options = [...(setting.choices || []), ...(value as string[]).filter((p) => !(setting.choices || []).includes(p))];
        return (
          <Wrap spacing={3}>
            {options.map((protocol) => (
              <WrapItem key={protocol}>
                <Checkbox
                  size="sm"
                  isChecked={value.includes(protocol)}
                  onChange={(e) =>
                    setField(
                      setting.key,
                      e.target.checked ? [...value, protocol] : value.filter((p: string) => p !== protocol)
                    )
                  }
                >
                  {protocol}
                </Checkbox>
              </WrapItem>
            ))}
          </Wrap>
        );
      }
      default:
        return (
          <Input
            {...common}
            dir={setting.type === "url" || setting.type === "stub_link" ? "ltr" : undefined}
            fontFamily={setting.type === "stub_link" ? "mono" : undefined}
            maxLength={setting.max_length || undefined}
            value={String(value)}
            onChange={(e) => setField(setting.key, e.target.value)}
          />
        );
    }
  };

  const fieldHint = (setting: Setting) => {
    const key = setting.key;
    if (key === "SUB_PROFILE_TITLE_EMOJI") return null;
    if (key === "SUB_PROFILE_TITLE")
      return (
        <FormHelperText color={colors.muted}>
          {t("settings.titlePreview")}{" "}
          <Code fontSize="xs" whiteSpace="pre-wrap">
            {`${draft.SUB_PROFILE_TITLE} ${draft.SUB_PROFILE_TITLE_EMOJI} username`}
          </Code>
        </FormHelperText>
      );
    if (/^(EXPIRED|DELETED|REVOKED)_SUB_SUPPORT_URL$/.test(key) && draft[key] === "")
      return (
        <FormHelperText color={colors.muted}>
          {t("settings.stubSupportEmpty", { url: String(draft.SUB_SUPPORT_URL) || t("settings.empty") })}
        </FormHelperText>
      );
    const helpKey = setting.type === "titles" || setting.type === "stub_link" ? setting.type : key;
    const help = t(`settings.help.${helpKey}`, { defaultValue: "" });
    return help ? <FormHelperText color={colors.muted}>{help}</FormHelperText> : null;
  };

  const renderField = (setting: Setting) => {
    const dirty = isFieldDirty(setting, draft);
    const overriddenByDefault =
      setting.key.startsWith("USE_CUSTOM_JSON_FOR_") && draft.USE_CUSTOM_JSON_DEFAULT === true;
    const inline = setting.type === "bool";
    return (
      <FormControl
        key={setting.key}
        isInvalid={!!errors[setting.key]}
        borderWidth="1px"
        borderRadius="md"
        p={3}
        opacity={overriddenByDefault ? 0.7 : 1}
      >
        <Flex
          gap={2}
          flexWrap="wrap"
          alignItems="center"
          justifyContent="space-between"
          mb={inline ? 0 : 2}
        >
          <Box minW={0}>
            <FormLabel mb={0} fontSize="sm" fontWeight="medium">
              {fieldLabel(setting.key)}
            </FormLabel>
            <Text fontSize="2xs" color={colors.muted} fontFamily="mono" wordBreak="break-all">
              {setting.key}
            </Text>
          </Box>
          <HStack spacing={2} flexWrap="wrap">
            {dirty && <Badge colorScheme="orange">{t("settings.unsaved")}</Badge>}
            <Badge colorScheme={SOURCE_COLORS[setting.source]}>
              {t(`settings.source.${setting.source}`)}
            </Badge>
            {setting.source === "ui" && (
              <Tooltip
                label={`${t(`settings.resetTo.${setting.reset_source}`)}: ${displayValue(setting, setting.reset_value)}`}
              >
                <Button
                  size="xs"
                  variant="outline"
                  leftIcon={<ResetIcon />}
                  isLoading={resetting === setting.key}
                  onClick={() => reset(setting.key)}
                >
                  {t("settings.reset")}
                </Button>
              </Tooltip>
            )}
            {inline && renderInput(setting)}
          </HStack>
        </Flex>
        {!inline && renderInput(setting)}
        {fieldHint(setting)}
        {errors[setting.key] && <FormErrorMessage>{errorText(errors[setting.key])}</FormErrorMessage>}
      </FormControl>
    );
  };

  const renderGroup = (group: string) => {
    const settings = (data?.settings || []).filter((s) => s.group === group);
    return (
      <VStack align="stretch" spacing={3}>
        <Text fontSize="sm" color={colors.muted}>
          {t(`settings.groupHelp.${group}`)}
        </Text>
        {group === "auto_server" && (
          <Alert status="info" borderRadius="md" fontSize="sm">
            <AlertIcon />
            <AlertDescription>{t("settings.auto.jsonOnly")}</AlertDescription>
          </Alert>
        )}
        {groupWarnings(group).map((warning) => (
          <Alert key={warning} status="warning" borderRadius="md" fontSize="sm">
            <AlertIcon />
            <AlertDescription>{warning}</AlertDescription>
          </Alert>
        ))}
        {group === "client_formats" && draft.USE_CUSTOM_JSON_DEFAULT === true && (
          <Alert status="info" borderRadius="md" fontSize="sm">
            <AlertIcon />
            <AlertDescription>{t("settings.customJsonDefaultOn")}</AlertDescription>
          </Alert>
        )}
        {settings.map(renderField)}
      </VStack>
    );
  };

  const renderStubs = () => (
    <VStack align="stretch" spacing={3}>
      <ButtonGroup size="sm" isAttached variant="outline" flexWrap="wrap" alignSelf="flex-start">
        {STUB_GROUPS.map((group) => (
          <Button
            key={group}
            onClick={() => setStubGroup(group)}
            colorScheme={stubGroup === group ? "primary" : "gray"}
            variant={stubGroup === group ? "solid" : "outline"}
          >
            {t(`settings.stub.${group}`)}
            <MarkDot mark={groupMark([group])} />
          </Button>
        ))}
      </ButtonGroup>
      {renderGroup(stubGroup)}
    </VStack>
  );

  return (
    <>
      <Modal
        isOpen={isEditingSettings}
        onClose={requestClose}
        size={modalSize}
        scrollBehavior="inside"
        closeOnOverlayClick={false}
      >
        <ModalOverlay bg="blackAlpha.300" backdropFilter="blur(10px)" />
        <ModalContent mx={{ base: 0, md: 3 }}>
          <ModalHeader pt={6} pr={12}>
            <HStack gap={2}>
              <Icon color="primary">
                <SettingsIcon color="white" />
              </Icon>
              <Text fontWeight="semibold" fontSize="lg">
                {t("settings.title")}
              </Text>
            </HStack>
            <Text fontSize="xs" fontWeight="normal" color={colors.muted} mt={2}>
              {t("settings.description")}
            </Text>
          </ModalHeader>
          <ModalCloseButton mt={3} />
          <ModalBody px={{ base: 3, md: 6 }}>
            {loading || !data ? (
              <Flex justifyContent="center" py={10}>
                <Spinner />
              </Flex>
            ) : (
              <Tabs index={tabIndex} onChange={setTabIndex} size="sm" variant="soft-rounded" colorScheme="primary">
                {/* wraps onto a second line instead of scrolling */}
                <TabList flexWrap="wrap" gap={1} pb={2}>
                  {TABS.map((tab) => (
                    <Tab key={tab.id} whiteSpace="nowrap" {...colors.tab}>
                      {t(`settings.tab.${tab.id}`)}
                      <MarkDot mark={groupMark(tab.groups)} />
                    </Tab>
                  ))}
                </TabList>
                <TabPanels>
                  {TABS.map((tab) => (
                    <TabPanel key={tab.id} px={0}>
                      {tab.id === "stubs" ? renderStubs() : renderGroup(tab.groups[0])}
                    </TabPanel>
                  ))}
                </TabPanels>
              </Tabs>
            )}
          </ModalBody>
          <ModalFooter>
            <HStack w="full" justifyContent="space-between" flexWrap="wrap" gap={2}>
              <Text fontSize="xs" color={colors.muted}>
                {dirtyKeys.length > 0 ? t("settings.unsavedCount", { count: dirtyKeys.length }) : ""}
              </Text>
              <HStack>
                <Button size="sm" variant="outline" onClick={requestClose}>
                  {t("cancel")}
                </Button>
                {/* nothing to save: gray rather than a faded blue, so it still reads */}
                <Button
                  size="sm"
                  colorScheme={dirtyKeys.length === 0 && !linksEditing ? "gray" : "primary"}
                  _disabled={{ opacity: 0.75, cursor: "not-allowed" }}
                  onClick={save}
                  isLoading={saving}
                  isDisabled={dirtyKeys.length === 0 && !linksEditing}
                >
                  {t("settings.save")}
                </Button>
              </HStack>
            </HStack>
          </ModalFooter>
        </ModalContent>
      </Modal>

      <Modal isCentered isOpen={confirmClose} onClose={() => setConfirmClose(false)} size="sm">
        <ModalOverlay bg="blackAlpha.300" backdropFilter="blur(10px)" />
        <ModalContent mx="3">
          <ModalHeader fontSize="md">{t("settings.discardTitle")}</ModalHeader>
          <ModalBody>
            <Text fontSize="sm">{t("settings.discardPrompt", { count: Math.max(dirtyKeys.length, 1) })}</Text>
          </ModalBody>
          <ModalFooter>
            <HStack>
              <Button size="sm" variant="outline" onClick={() => setConfirmClose(false)}>
                {t("settings.keepEditing")}
              </Button>
              <Button size="sm" colorScheme="red" onClick={close}>
                {t("settings.discard")}
              </Button>
            </HStack>
          </ModalFooter>
        </ModalContent>
      </Modal>
    </>
  );
};
