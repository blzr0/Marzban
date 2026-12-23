import { useColorModeValue } from "@chakra-ui/react";

// colours of the settings window only, picked for at least 4.5:1 against the
// modal background in both themes (white / gray.700); the panel theme stays as is
export const useSettingsColors = () => {
  const muted = useColorModeValue("gray.600", "gray.400");
  const warning = useColorModeValue("yellow.700", "yellow.300");
  const tabColor = useColorModeValue("gray.600", "gray.300");
  const tabHoverBg = useColorModeValue("gray.100", "whiteAlpha.200");
  const tabHoverColor = useColorModeValue("gray.800", "white");
  const tabSelectedBg = useColorModeValue("primary.700", "primary.200");
  const tabSelectedColor = useColorModeValue("white", "gray.900");
  return {
    muted,
    warning,
    // _selected comes after _hover so a hovered selected tab keeps its colours
    tab: {
      color: tabColor,
      _hover: { bg: tabHoverBg, color: tabHoverColor },
      _selected: { bg: tabSelectedBg, color: tabSelectedColor },
    },
  };
};
