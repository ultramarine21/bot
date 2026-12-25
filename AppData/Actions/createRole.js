module.exports = {
  category: "Roles",
  data: {
    name: "Create Role",
    color: "#000000"
  },
  UI: [
    {
      element: "input",
      name: "Name",
      storeAs: "roleName"
    },
    "-",
    {
      element: "input",
      name: "Primary Color",
      storeAs: "color"
    },
    {
      nameSchemes: ["Secondary Color", "Tertiary Color"],
      element: "inputGroup",
      storeAs: ["color2", "color3"]
    },
    "_",
    {
      element: "input",
      name: "Reason",
      storeAs: "reason",
      placeholder: "Optional"
    },
    "-",
    {
      element: "toggle",
      name: "Display Role Separately?",
      storeAs: "hoist"
    },
    "_",
    {
      element: "toggle",
      name: "Make Role Mentionable",
      storeAs: "mentionable"
    },
    "-",
    {
      element: "store",
      storeAs: "store"
    }
  ],

  subtitle: "Name: $[roleName]$",
  compatibility: ["Any"],

  async run(values, message, client, bridge) {
    let roleParameters = {
      name: bridge.transf(values.roleName),
      colors: {
        primary: parseInt(
          bridge.transf(values.color).replace("#", ""),
          16,
        ),
        secondary: parseInt(
          bridge.transf(values.color2).replace("#", ""),
          16,
        ),
        tertiary: parseInt(
          bridge.transf(values.color3).replace("#", ""),
          16,
        )
      },
      hoist: values.hoist,
      reason:
        values.reason != ""
          ? bridge.transf(values.reason)
          : "-",
      mentionable: values.mentionable,
    };

    let role = await bridge.guild.createRole(roleParameters)
    bridge.store(values.store, role)
  },
};
