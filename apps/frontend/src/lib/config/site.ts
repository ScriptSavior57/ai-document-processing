export type SiteConfig = typeof siteConfig;

export const siteConfig = {
  name: "AI図面解析",
  description: "AI図面解析",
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
