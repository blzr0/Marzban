import {
  Alert,
  AlertDescription,
  AlertIcon,
  Badge,
  Box,
  Button,
  chakra,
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
  Select,
  Spinner,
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
} from "@chakra-ui/react";
import {
  AdjustmentsHorizontalIcon,
  ArrowUturnLeftIcon,
} from "@heroicons/react/24/outline";
import { useDashboard } from "contexts/DashboardContext";
import { FC, useEffect, useMemo, useState } from "react";
import { useTranslation } from "react-i18next";
import { fetch } from "service/http";
import { Setting, SettingsResponse, SettingValue } from "types/Settings";
import { Icon } from "./Icon";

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

const GROUPS = [
  "panel",
  "subscription",
  "expired_sub",
  "deleted_sub",
  "revoked_sub",
  "client_formats",
];

const SOURCE_COLORS = { ui: "blue", env: "green", default: "gray" };

// what the inputs hold: titles one per line, everything else as is
type FormValue = string | boolean;
type Draft = Record<string, FormValue>;
type Errors = Record<string, string>;

const toForm = (setting: Setting, value: SettingValue = setting.value): FormValue =>
  Array.isArray(value) ? value.join("\n") : value;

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
  const { isEditingSettings, onEditingSettings } = useDashboard();
  const { t } = useTranslation();
  const toast = useToast();
  const { colorMode } = useColorMode();
  const modalSize = useBreakpointValue({ base: "full", md: "4xl" });

  const [data, setData] = useState<SettingsResponse | null>(null);
  const [draft, setDraft] = useState<Draft>({});
  const [errors, setErrors] = useState<Errors>({});
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [resetting, setResetting] = useState<string | null>(null);
  const [tabIndex, setTabIndex] = useState(0);
  const [confirmClose, setConfirmClose] = useState(false);

  const byKey = useMemo(
    () => Object.fromEntries((data?.settings || []).map((s) => [s.key, s])),
    [data]
  );
  const dirtyKeys = useMemo(
    () => (data?.settings || []).filter((s) => isFieldDirty(s, draft)).map((s) => s.key),
    [data, draft]
  );
  const warnings = useMemo(
    () => Object.fromEntries((data?.warnings || []).map((w) => [w.group, w.missing])),
    [data]
  );

  const load = () => {
    setLoading(true);
    fetch<SettingsResponse>("/settings")
      .then((res) => {
        setData(res);
        setDraft(draftFrom(res.settings));
        setErrors({});
      })
      .catch(() =>
        toast({ title: t("settings.loadError"), status: "error", isClosable: true, position: "top", duration: 3000 })
      )
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    if (isEditingSettings) {
      setTabIndex(0);
      setConfirmClose(false);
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
    if (dirtyKeys.length > 0) setConfirmClose(true);
    else close();
  };

  const setField = (key: string, value: FormValue) => {
    setDraft((d) => ({ ...d, [key]: value }));
    if (errors[key])
      setErrors((e) => {
        const { [key]: _, ...rest } = e;
        return rest;
      });
  };

  const fieldLabel = (key: string) => t(`settings.field.${key}`);

  // obvious mistakes are caught before the request; the server checks everything again
  const localErrors = (): Errors => {
    const found: Errors = {};
    for (const key of dirtyKeys) {
      const setting = byKey[key];
      const value = draft[key];
      if (setting.type === "titles" && String(value).split("\n").some((line) => line.includes("|")))
        found[key] = t("settings.error.pipe");
      if (setting.type === "interval" && !/^\s*[1-9]\d*\s*$/.test(String(value)))
        found[key] = t("settings.error.interval");
      if (key === "DASHBOARD_TITLE" && !String(value).trim())
        found[key] = t("settings.error.required");
    }
    return found;
  };

  const showErrors = (found: Errors) => {
    setErrors(found);
    const firstGroup = GROUPS.findIndex((g) =>
      Object.keys(found).some((key) => byKey[key]?.group === g)
    );
    if (firstGroup >= 0) setTabIndex(firstGroup);
    toast({ title: t("settings.fixErrors"), status: "error", isClosable: true, position: "top", duration: 3000 });
  };

  const afterChange = (res: SettingsResponse, keys: string[], keepDraft: Draft) => {
    setData(res);
    setDraft({ ...draftFrom(res.settings), ...keepDraft });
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
        setErrors(({ [key]: _, ...rest }) => rest);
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
    if (Array.isArray(value)) return value.length ? value.join(" | ") : t("settings.empty");
    return value === "" ? t("settings.empty") : value;
  };

  const optionStyle = {
    option: { backgroundColor: colorMode === "dark" ? "#222C3B" : "white" },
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
        return (
          <Input
            {...common}
            maxW="140px"
            type="number"
            min={1}
            step={1}
            inputMode="numeric"
            value={String(value)}
            onChange={(e) => setField(setting.key, e.target.value)}
          />
        );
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
    if (key === "SUB_PROFILE_TITLE" || key === "SUB_PROFILE_TITLE_EMOJI") {
      if (key === "SUB_PROFILE_TITLE_EMOJI") return null;
      return (
        <FormHelperText>
          {t("settings.titlePreview")}{" "}
          <Code fontSize="xs" whiteSpace="pre-wrap">
            {`${draft.SUB_PROFILE_TITLE} ${draft.SUB_PROFILE_TITLE_EMOJI} username`}
          </Code>
        </FormHelperText>
      );
    }
    if (/^(EXPIRED|DELETED|REVOKED)_SUB_SUPPORT_URL$/.test(key) && draft[key] === "")
      return (
        <FormHelperText>
          {t("settings.stubSupportEmpty", { url: String(draft.SUB_SUPPORT_URL) || t("settings.empty") })}
        </FormHelperText>
      );
    const helpKey = setting.type === "titles" || setting.type === "stub_link" ? setting.type : key;
    const help = t(`settings.help.${helpKey}`, { defaultValue: "" });
    return help ? <FormHelperText>{help}</FormHelperText> : null;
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
        opacity={overriddenByDefault ? 0.6 : 1}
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
            <Text fontSize="2xs" color="gray.500" fontFamily="mono" wordBreak="break-all">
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
        <FormErrorMessage>{errors[setting.key]}</FormErrorMessage>
      </FormControl>
    );
  };

  const renderGroup = (group: string) => {
    const settings = (data?.settings || []).filter((s) => s.group === group);
    const missing = warnings[group];
    return (
      <VStack align="stretch" spacing={3}>
        <Text fontSize="sm" color="gray.500">
          {t(`settings.groupHelp.${group}`)}
        </Text>
        {missing && (
          <Alert status="warning" borderRadius="md" fontSize="sm">
            <AlertIcon />
            <AlertDescription>
              {t("settings.stubIncomplete", { fields: missing.map(fieldLabel).join(", ") })}
            </AlertDescription>
          </Alert>
        )}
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

  const groupHasErrors = (group: string) =>
    Object.keys(errors).some((key) => byKey[key]?.group === group);
  const groupIsDirty = (group: string) => dirtyKeys.some((key) => byKey[key]?.group === group);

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
          <ModalHeader pt={6}>
            <HStack gap={2}>
              <Icon color="primary">
                <SettingsIcon color="white" />
              </Icon>
              <Text fontWeight="semibold" fontSize="lg">
                {t("settings.title")}
              </Text>
            </HStack>
            <Text fontSize="xs" fontWeight="normal" color="gray.500" mt={2}>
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
                <TabList overflowX="auto" overflowY="hidden" pb={2} gap={1}>
                  {GROUPS.map((group) => (
                    <Tab key={group} whiteSpace="nowrap" flexShrink={0} position="relative">
                      {t(`settings.group.${group}`)}
                      {(warnings[group] || groupHasErrors(group) || groupIsDirty(group)) && (
                        <Box
                          as="span"
                          ml={1.5}
                          w={2}
                          h={2}
                          rounded="full"
                          display="inline-block"
                          bg={groupHasErrors(group) ? "red.400" : warnings[group] ? "yellow.400" : "orange.300"}
                        />
                      )}
                    </Tab>
                  ))}
                </TabList>
                <TabPanels>
                  {GROUPS.map((group) => (
                    <TabPanel key={group} px={0}>
                      {renderGroup(group)}
                    </TabPanel>
                  ))}
                </TabPanels>
              </Tabs>
            )}
          </ModalBody>
          <ModalFooter>
            <HStack w="full" justifyContent="space-between" flexWrap="wrap" gap={2}>
              <Text fontSize="xs" color="gray.500">
                {dirtyKeys.length > 0 ? t("settings.unsavedCount", { count: dirtyKeys.length }) : ""}
              </Text>
              <HStack>
                <Button size="sm" variant="outline" onClick={requestClose}>
                  {t("cancel")}
                </Button>
                <Button
                  size="sm"
                  colorScheme="primary"
                  onClick={save}
                  isLoading={saving}
                  isDisabled={dirtyKeys.length === 0}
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
            <Text fontSize="sm">{t("settings.discardPrompt", { count: dirtyKeys.length })}</Text>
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
