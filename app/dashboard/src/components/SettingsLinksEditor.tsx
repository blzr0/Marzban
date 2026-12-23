import {
  Badge,
  Box,
  Button,
  chakra,
  Flex,
  HStack,
  IconButton,
  Switch,
  Text,
  Textarea,
  Tooltip,
  VStack,
} from "@chakra-ui/react";
import {
  ArrowDownIcon,
  ArrowUpIcon,
  ExclamationTriangleIcon,
  PencilIcon,
  PlusIcon,
  TrashIcon,
} from "@heroicons/react/24/outline";
import { FC, useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { fetch } from "service/http";
import { ExtraLink, LinkInfo } from "types/Settings";

const iconStyle = { baseStyle: { w: 4, h: 4 } };
const UpIcon = chakra(ArrowUpIcon, iconStyle);
const DownIcon = chakra(ArrowDownIcon, iconStyle);
const EditIcon = chakra(PencilIcon, iconStyle);
const DeleteIcon = chakra(TrashIcon, iconStyle);
const AddIcon = chakra(PlusIcon, iconStyle);
export const WarnIcon = chakra(ExclamationTriangleIcon, {
  baseStyle: { w: 4, h: 4, color: "yellow.500" },
});

type Props = {
  value: ExtraLink[];
  info: Record<string, LinkInfo>;
  onChange: (value: ExtraLink[]) => void;
  onInfo: (link: string, info: LinkInfo) => void;
  onEditingChange: (editing: boolean) => void;
  errorIndex?: number;
};

// row being edited: its index (value.length for a new one) and the text so far
type Editing = { index: number; text: string; error: string | null; checking: boolean };

export const SettingsLinksEditor: FC<Props> = ({
  value,
  info,
  onChange,
  onInfo,
  onEditingChange,
  errorIndex,
}) => {
  const { t } = useTranslation();
  const [editing, setEditing] = useState<Editing | null>(null);

  useEffect(() => onEditingChange(editing !== null), [editing !== null]);

  const move = (index: number, delta: number) => {
    const next = [...value];
    const [item] = next.splice(index, 1);
    next.splice(index + delta, 0, item);
    onChange(next);
  };

  // the same parser the subscription uses decides; a refused link stays in the editor
  const commit = () => {
    if (!editing) return;
    const link = editing.text.trim();
    if (!link) return setEditing({ ...editing, error: t("settings.error.link_empty_row") });
    const unchanged = editing.index < value.length && value[editing.index].link === link;
    if (unchanged) return setEditing(null);
    setEditing({ ...editing, checking: true, error: null });
    fetch<LinkInfo>("/settings/parse-link", { method: "POST", body: { link } })
      .then((result) => {
        if (!result.valid) {
          setEditing({ ...editing, checking: false, error: t("settings.links.invalid") });
          return;
        }
        onInfo(link, result);
        const next = [...value];
        if (editing.index < value.length) next[editing.index] = { ...next[editing.index], link };
        else next.push({ link, enabled: true });
        onChange(next);
        setEditing(null);
      })
      .catch(() => setEditing({ ...editing, checking: false, error: t("settings.saveError") }));
  };

  const renderEditor = () =>
    editing && (
      <Box borderWidth="1px" borderRadius="md" p={2} borderColor={editing.error ? "red.400" : "primary.400"}>
        <Textarea
          size="sm"
          rows={3}
          dir="ltr"
          fontFamily="mono"
          fontSize="xs"
          autoFocus
          value={editing.text}
          placeholder="vless://…#Name"
          onChange={(e) => setEditing({ ...editing, text: e.target.value, error: null })}
        />
        {editing.error && (
          <Text fontSize="xs" color="red.400" mt={1}>
            {editing.error}
          </Text>
        )}
        <HStack justifyContent="flex-end" mt={2}>
          <Button size="xs" variant="outline" onClick={() => setEditing(null)}>
            {t("cancel")}
          </Button>
          <Button size="xs" colorScheme="primary" onClick={commit} isLoading={editing.checking}>
            {t("settings.links.done")}
          </Button>
        </HStack>
      </Box>
    );

  return (
    <VStack align="stretch" spacing={2}>
      {value.length === 0 && !editing && (
        <Text fontSize="sm" color="gray.500">
          {t("settings.links.empty")}
        </Text>
      )}
      {value.map((item, index) => {
        if (editing?.index === index) return <Box key={index}>{renderEditor()}</Box>;
        const meta = info[item.link];
        const name = meta?.remark || t("settings.links.noName");
        return (
          <Flex
            key={index}
            borderWidth="1px"
            borderRadius="md"
            borderColor={errorIndex === index + 1 ? "red.400" : undefined}
            px={2}
            py={1.5}
            gap={2}
            alignItems="center"
            flexWrap="wrap"
            opacity={item.enabled ? 1 : 0.55}
          >
            <Tooltip label={item.enabled ? t("settings.links.turnOff") : t("settings.links.turnOn")}>
              <Box>
                <Switch
                  size="sm"
                  isChecked={item.enabled}
                  onChange={(e) => {
                    const next = [...value];
                    next[index] = { ...item, enabled: e.target.checked };
                    onChange(next);
                  }}
                />
              </Box>
            </Tooltip>
            <Text fontSize="sm" flex="1" minW="120px" noOfLines={1} title={name}>
              {name}
            </Text>
            <HStack spacing={1}>
              {meta?.protocol && <Badge fontSize="2xs">{meta.protocol}</Badge>}
              {meta?.port && <Badge fontSize="2xs" variant="outline">{meta.port}</Badge>}
              {meta && !meta.valid && (
                <Tooltip label={t("settings.links.invalidEnv")}>
                  <Box as="span" display="inline-flex">
                    <WarnIcon />
                  </Box>
                </Tooltip>
              )}
            </HStack>
            <HStack spacing={0.5}>
              <IconButton size="xs" variant="ghost" aria-label={t("settings.moveUp")} icon={<UpIcon />}
                isDisabled={index === 0 || !!editing} onClick={() => move(index, -1)} />
              <IconButton size="xs" variant="ghost" aria-label={t("settings.moveDown")} icon={<DownIcon />}
                isDisabled={index === value.length - 1 || !!editing} onClick={() => move(index, 1)} />
              <IconButton size="xs" variant="ghost" aria-label={t("settings.links.edit")} icon={<EditIcon />}
                isDisabled={!!editing}
                onClick={() => setEditing({ index, text: item.link, error: null, checking: false })} />
              <IconButton size="xs" variant="ghost" aria-label={t("delete")} icon={<DeleteIcon />}
                isDisabled={!!editing} onClick={() => onChange(value.filter((_, i) => i !== index))} />
            </HStack>
          </Flex>
        );
      })}
      {editing?.index === value.length && renderEditor()}
      {!editing && (
        <Button size="sm" variant="outline" leftIcon={<AddIcon />} alignSelf="flex-start"
          onClick={() => setEditing({ index: value.length, text: "", error: null, checking: false })}>
          {t("settings.links.add")}
        </Button>
      )}
      {value.some((item) => info[item.link] && !info[item.link].valid) && (
        <HStack fontSize="xs" color="yellow.600" _dark={{ color: "yellow.300" }} alignItems="flex-start">
          <WarnIcon flexShrink={0} mt={0.5} />
          <Text>{t("settings.links.invalidEnvNote")}</Text>
        </HStack>
      )}
    </VStack>
  );
};
