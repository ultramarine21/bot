module.exports = {
  category: "Roles",
  data: {
    name: "Edit Role",
    category: { value: "", type: "unchanged" }
  },
  UI: [
    {
      element: "role",
      storeAs: "role",
    },
    "-",
    {
      element: "dropdown",
      storeAs: "nameChange",
      extraField: "name",
      name: "Name",
      choices: [
        { name: "Don't Change" },
        { name: "Change", field: true, placeholder: "New Name" }
      ]
    },
    "-",
    {
      name: "Primary Role Color",
      storeAs: "colorChange",
      element: "dropdown",
      extraField: "color",
      choices: [
        { name: "Don't Change" },
        { name: "Change", field: true, placeholder: "HEX Color" }
      ]
    },
    "_",
    {
      name: "Secondary Color",
      storeAs: "colorChange2",
      element: "dropdown",
      extraField: "color2",
      choices: [
        { name: "Don't Change" },
        { name: "Change", field: true, placeholder: "HEX Color" }
      ]
    },
    "_",
    {
      name: "Tertiary Color",
      storeAs: "colorChange3",
      element: "dropdown",
      extraField: "color3",
      choices: [
        { name: "Don't Change" },
        { name: "Change", field: true, placeholder: "HEX Color" }
      ]
    },
    "-",
    {
      name: "Role Position",
      element: "dropdown",
      storeAs: "positionChange",
      extraField: "position",
      choices: [
        { name: "Don't Change" },
        { name: "Change", field: true, placeholder: "New Position Number" }
      ]
    },
    "-",
    {
      element: "image",
      optional: true,
      name: "Role Icon",
      storeAs: "icon",
      additionalOptions: {
        unchanged: { name: "Unchanged", field: false }
      }
    },
    "-",
    {
      element: "dropdown",
      name: "Display Role Separately",
      storeAs: "hoisted",
      choices: [
        { name: "Don't Change" },
        { name: "Disabled" },
        { name: "Enabled" },
      ]
    },
    "-",
    {
      element: "dropdown",
      name: "Mentionability",
      storeAs: "mentionability",
      choices: [
        { name: "Don't Change" },
        { name: "Disabled" },
        { name: "Enabled" },
      ]
    },
  ],

  compatibility: ["Any"],
  subtitle: (data, constants) => {
    return `Role: ${constants.role(data.role)}`
  },

  async run(values, message, client, bridge) {
    let role = await bridge.getRole(values.role)

    let edits = {}

    if (values.nameChange == 'Change') {
      edits.name = bridge.transf(values.name);
    }

    if (values.colorChange == 'Change') {
      if (!edits.colors) edits.colors = {};
      edits.colors.primaryColor = parseInt(bridge.transf(values.color).replace("#", ""), 16)
    }

    if (values.colorChange2 == 'Change') {
      if (!edits.colors) edits.colors = {};
      edits.colors.secondaryColor = parseInt(bridge.transf(values.color2).replace("#", ""), 16)
    }

    if (values.colorChange3 == 'Change') {
      if (!edits.colors) edits.colors = {};
      edits.colors.tertiaryColor = parseInt(bridge.transf(values.color3).replace("#", ""), 16)
    }

    if (values.hoisted == 'Enabled') {
      edits.hoisted = true;
    }
    if (values.hoisted == 'Disabled') {
      edits.hoisted = false;
    }

    if (values.mentionability == 'Enabled') {
      edits.mentionable = true;
    }
    if (values.mentionability == 'Disabled') {
      edits.mentionable = false;
    }

    if (values.positionChange == 'Change') {
      let newPosition = Number(bridge.transf(values.position))
      bridge.guild.editRolePositions(
        [
          { id: role.id, position: newPosition }
        ]
      )
    }
    if (values.icon.type != 'unchanged') {
      edits.icon = (await bridge.getImage(values.icon))
    }

    role.edit(edits);
  },
};
