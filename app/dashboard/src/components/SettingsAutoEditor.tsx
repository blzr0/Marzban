import {
  Box,
  Button,
  chakra,
  Checkbox,
  Flex,
  HStack,
  IconButton,
  Input,
  Text,
  VStack,
  Wrap,
  WrapItem,
} from "@chakra-ui/react";
import { ArrowDownIcon, ArrowUpIcon, PlusIcon, TrashIcon } from "@heroicons/react/24/outline";
import { FC } from "react";
import { useTranslation } from "react-i18next";
import { AutoGroup } from "types/Settings";
import { useSettingsColors } from "./SettingsColors";
import { WarnIcon } from "./SettingsLinksEditor";

const iconStyle = { baseStyle: { w: 4, h: 4 } };
const UpIcon = chakra(ArrowUpIcon, iconStyle);
const DownIcon = chakra(ArrowDownIcon, iconStyle);
const DeleteIcon = chakra(TrashIcon, iconStyle);
const AddIcon = chakra(PlusIcon, iconStyle);

export const Warning: FC<{ children: string }> = ({ children }) => {
  const { warning } = useSettingsColors();
  return (
    <HStack fontSize="xs" color={warning} alignItems="flex-start" spacing={1.5}>
      <WarnIcon flexShrink={0} mt={0.5} color={warning} />
      <Text>{children}</Text>
    </HStack>
  );
};

// inbound tags as checkboxes; a saved tag that no longer exists stays, with a warning
export const TagPicker: FC<{
  tags: string[];
  value: string[];
  onChange: (value: string[]) => void;
}> = ({ tags, value, onChange }) => {
  const { t } = useTranslation();
  const { warning } = useSettingsColors();
  const missing = value.filter((tag) => !tags.includes(tag));
  const toggle = (tag: string, on: boolean) =>
    onChange(on ? [...value, tag] : value.filter((v) => v !== tag));
  return (
    <VStack align="stretch" spacing={1.5}>
      <Wrap spacing={3}>
        {[...tags, ...missing].map((tag) => (
          <WrapItem key={tag}>
            <Checkbox size="sm" isChecked={value.includes(tag)} onChange={(e) => toggle(tag, e.target.checked)}>
              <Text as="span" fontSize="sm" color={missing.includes(tag) ? warning : undefined}>
                {tag}
              </Text>
            </Checkbox>
          </WrapItem>
        ))}
      </Wrap>
      {missing.length > 0 && <Warning>{t("settings.tagMissing", { tags: missing.join(", ") })}</Warning>}
    </VStack>
  );
};

type Props = {
  value: AutoGroup[];
  tags: string[];
  // active hosts per inbound tag; null until loaded
  hostCounts: Record<string, number> | null;
  onChange: (value: AutoGroup[]) => void;
  errorIndex?: number;
};

export const SettingsAutoEditor: FC<Props> = ({ value, tags, hostCounts, onChange, errorIndex }) => {
  const { t } = useTranslation();
  const { muted } = useSettingsColors();
  const update = (index: number, group: AutoGroup) => {
    const next = [...value];
    next[index] = group;
    onChange(next);
  };
  const move = (index: number, delta: number) => {
    const next = [...value];
    const [item] = next.splice(index, 1);
    next.splice(index + delta, 0, item);
    onChange(next);
  };
  const names = value.map((g) => g.name.trim());

  return (
    <VStack align="stretch" spacing={2}>
      {value.length === 0 && (
        <Text fontSize="sm" color={muted}>
          {t("settings.auto.noProfiles")}
        </Text>
      )}
      {value.map((group, index) => {
        const servers = hostCounts
          ? group.tags.reduce((sum, tag) => sum + (hostCounts[tag] || 0), 0)
          : null;
        const duplicate = group.name.trim() !== "" && names.indexOf(group.name.trim()) !== index;
        return (
          <Box
            key={index}
            borderWidth="1px"
            borderRadius="md"
            p={2}
            borderColor={errorIndex === index + 1 || duplicate ? "red.400" : undefined}
          >
            <Flex gap={2} alignItems="center" mb={2}>
              <Input
                size="sm"
                borderRadius="6px"
                value={group.name}
                placeholder={t("settings.auto.namePlaceholder")}
                isInvalid={duplicate || group.name.trim() === ""}
                onChange={(e) => update(index, { ...group, name: e.target.value })}
              />
              <HStack spacing={0.5} flexShrink={0}>
                <IconButton size="xs" variant="ghost" aria-label={t("settings.moveUp")} icon={<UpIcon />}
                  isDisabled={index === 0} onClick={() => move(index, -1)} />
                <IconButton size="xs" variant="ghost" aria-label={t("settings.moveDown")} icon={<DownIcon />}
                  isDisabled={index === value.length - 1} onClick={() => move(index, 1)} />
                <IconButton size="xs" variant="ghost" aria-label={t("delete")} icon={<DeleteIcon />}
                  onClick={() => onChange(value.filter((_, i) => i !== index))} />
              </HStack>
            </Flex>
            <TagPicker tags={tags} value={group.tags} onChange={(next) => update(index, { ...group, tags: next })} />
            <VStack align="stretch" spacing={1} mt={1.5}>
              {duplicate && (
                <Text fontSize="xs" color="red.400">
                  {t("settings.error.group_name_taken", { name: group.name.trim() })}
                </Text>
              )}
              {group.tags.length === 0 && (
                <Text fontSize="xs" color="red.400">
                  {t("settings.auto.pickInbound")}
                </Text>
              )}
              {servers !== null && group.tags.length > 0 && servers < 2 && (
                <Warning>{t("settings.auto.tooFewServers", { count: servers })}</Warning>
              )}
            </VStack>
          </Box>
        );
      })}
      <Button size="sm" variant="outline" leftIcon={<AddIcon />} alignSelf="flex-start"
        onClick={() => onChange([...value, { name: "", tags: [] }])}>
        {t("settings.auto.add")}
      </Button>
    </VStack>
  );
};
