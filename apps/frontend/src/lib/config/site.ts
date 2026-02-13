export type SiteConfig = typeof siteConfig;

export const siteConfig = {
  name: "AI Drawing Analysis",
  description: "AI Drawing Analysis",
  navItems: [
    {
      label: "Jobs",
      href: "/jobs",
    },
    {
      label: "Management",
      href: "/management",
    },
  ],
  navMenuItems: [
    {
      label: "Logout",
      href: "/logout",
    },
  ],
  links: {
    github: "https://github.com/heroui-inc/heroui",
    twitter: "https://twitter.com/hero_ui",
    docs: "https://heroui.com",
    discord: "https://discord.gg/9b6yyZKmH4",
    sponsor: "https://patreon.com/jrgarciadev",
  },
};
