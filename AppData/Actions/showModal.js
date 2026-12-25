const { ComponentTypes } = require("oceanic.js")

let boilerplate = {
  storage_select: {
    element: "menu",
    max: 1,
    required: true,
    storeAs: "storage",
    types: {
      storage: "Storage",
    },
    UItypes: {
      storage: {
        name: "Selection Storage",
        inheritData: true,
        autoHeight: true,
        pullVariables: true,
        UI: [
          {
            element: "storage",
            name: "Store Selection List As",
            storeAs: "storeSelectionAs",
          },
        ],
      },
    },
  },

  styling: (additionalOptions) => {
    return {
      element: "menu",
      max: 1,
      required: true,
      name: "Styling",
      types: {
        styling: "Styling",
      },
      storeAs: "styling",
      UItypes: {
        styling: {
          name: "Styling",
          height: additionalOptions.height,
          inheritData: true,
          UI: additionalOptions.UI,
        },
      },
    }
  },

  typed_select: (additionalOptions) => {
    return {
      name: `${additionalOptions.type} Select Menu`,
      data: { min: "1", max: "1", placeholder: "", persistency: { type: "temporary", value: "60" } },
      UI: [
        {
          element: "input",
          storeAs: "label",
          name: "Label",
        },
        "-",
        boilerplate.storage_select,
        "-",
        boilerplate.styling({
          height: additionalOptions.additionalStyling?.length ? undefined : 184,
          UI: [
            {
              element: "input",
              storeAs: "placeholder",
              name: "Placeholder",
              placeholder: "Optional",
            },
            "-",
            {
              element: "inputGroup",
              nameSchemes: ["Min Selections", "Max Selections"],
              storeAs: ["min", "max"],
            },
            ...(additionalOptions.additionalStyling || []),
          ],
        }),
      ],
    }
  },
}

let componentUIs = {
  select_menu: {
    name: "Select Menu",
    data: { min: "1", max: "1", placeholder: "", options: [], persistency: { type: "temporary", value: "60" } },
    UI: [
      {
        element: "input",
        storeAs: "label",
        name: "Label",
      },
      "_",
      {
        element: "input",
        storeAs: "description",
        name: "Description",
      },
      "-",
      boilerplate.storage_select,
      "_",
      {
        element: "menu",
        storeAs: "options",
        name: "Options",
        max: 25,
        types: {
          option: "Option",
        },
        UItypes: {
          option: {
            name: "Option",
            data: { label: "Option", value: "", description: "" },
            height: 606,
            UI: [
              {
                element: "input",
                storeAs: "label",
                name: "Label",
              },
              "_",
              {
                element: "input",
                storeAs: "description",
                name: "Description",
                placeholder: "Optional",
              },
              "_",
              {
                element: "input",
                storeAs: "value",
                name: "Value",
              },
              "-",
              {
                element: "inputGroup",
                nameSchemes: ["Emoji Name", "Emoji ID"],
                storeAs: ["emojiName", "emojiID"],
                placeholder: ["Optional", "Required for custom emojis"],
              },
              "-",
              {
                element: "actions",
                name: "If Selected, Run",
                storeAs: "actions",
              },
              "-",
              {
                element: "toggle",
                storeAs: "default",
                name: "Default",
              },
            ],
          },
        },
      },
      "_",
      {
        element: "toggle",
        name: "Required?",
        storeAs: "required",
      },
      "-",
      boilerplate.styling({
        height: 180,
        UI: [
          {
            element: "toggle",
            storeAs: "disabled",
            name: "Disabled",
          },
          "-",
          {
            element: "input",
            storeAs: "placeholder",
            name: "Placeholder",
            placeholder: "Optional",
          },
        ],
      }),
    ],
  },

  mentionable_select_menu: boilerplate.typed_select({ type: "Mentionable" }),
  role_select_menu: boilerplate.typed_select({ type: "Role" }),
  channel_select_menu: boilerplate.typed_select({
    type: "Channel",
    data: { includeTextChannels: true },
    additionalStyling: [
      "-",
      {
        element: "toggle",
        storeAs: "includeTextChannels",
        name: "Include Text Channels",
      },
      "_",
      {
        element: "toggle",
        storeAs: "includeVoiceChannels",
        name: "Include Voice Channels",
      },
      "_",
      {
        element: "toggle",
        storeAs: "includeCategories",
        name: "Include Categories",
      },
      "_",
      {
        element: "toggle",
        storeAs: "includeAnnouncementChannels",
        name: "Include Announcement Channels",
      },
      "_",
      {
        element: "toggle",
        storeAs: "includeAnnouncementThreadChannels",
        name: "Include Announcement Thread Channels",
      },
      "_",
      {
        element: "toggle",
        storeAs: "includePublicThreadChannels",
        name: "Include Public Thread Channels",
      },
      "_",
      {
        element: "toggle",
        storeAs: "includePrivateThreadChannels",
        name: "Include Private Thread Channels",
      },
      "_",
      {
        element: "toggle",
        storeAs: "includeStageChannels",
        name: "Include Stage Channels",
      },
      "_",
      {
        element: "toggle",
        storeAs: "includeForumChannels",
        name: "Include Forum Channels",
      },
    ],
  }),
  member_select_menu: boilerplate.typed_select({ type: "Member" }),
  text_display: {
    name: "Text Display",
    data: { required: false, options: [], },
    UI: [
      {
        element: "largeInput",
        storeAs: "text",
        name: "Text",
      },
    ],
  },
}

module.exports = {
  data: {
    name: "Show Modal",
  },
  aliases: ["Form", "Questionnaire", "Questions", "Popup", "Prompt", "Input"],
  category: "Interactions",
  UI: [
    {
      element: "interaction",
      storeAs: "interaction",
    },
    "_",
    {
      element: "toggle",
      storeAs: "replyToInteraction",
      name: "If Possible, Show To The Current Interaction",
    },
    "-",
    {
      element: "input",
      storeAs: "title",
      name: "Title",
    },
    "-",
    {
      element: "menu",
      max: 5,
      name: "Modal Elements",
      storeAs: "modalComponents",
      types: {
        input: "Input",
        select_menu: "Select Menu",
        role_select_menu: "Role Select Menu",
        channel_select_menu: "Channel Select Menu",
        member_select_menu: "Member Select Menu",
        text_display: "Text Display",
        radio_group: "Radio Group",
        checkbox_group: "Checkbox Group",
        checkbox: "Checkbox",
        upload: "File Upload",
      },
      UItypes: {
        input: {
          pullVariables: true,
          data: { label: "" },
          name: "Modal Input",
          preview: "`Label: ${option.data.label}`",
          UI: [
            {
              element: "dropdown",
              storeAs: "style",
              name: "Style",
              choices: [
                {
                  name: "Input",
                },
                {
                  name: "Paragraph",
                },
              ],
            },
            "-",
            {
              element: "input",
              name: "Label",
              storeAs: "label",
            },
            "_",
            {
              element: "input",
              storeAs: "value",
              name: "Pre-Defined Value",
              placeholder: "Optional",
            },
            "_",
            {
              element: "input",
              name: "Placeholder",
              storeAs: "placeholder",
              placeholder: "Optional",
            },
            "_",
            {
              element: "input",
              name: "Description",
              storeAs: "description",
              placeholder: "Optional",
            },
            "-",
            {
              element: "input",
              type: "number",
              name: "Minimum Length",
              storeAs: "min",
              placeholder: "Optional",
            },
            "_",
            {
              element: "input",
              type: "number",
              name: "Maximum Length",
              storeAs: "max",
              placeholder: "Optional",
            },
            "-",
            {
              element: "toggle",
              name: "Required?",
              storeAs: "required",
            },
            "-",
            {
              element: "store",
              storeAs: "store",
              name: "Store Value As",
            },
          ],
        },
        select_menu: componentUIs.select_menu,
        role_select_menu: componentUIs.role_select_menu,
        text_display: componentUIs.text_display,
        channel_select_menu: componentUIs.channel_select_menu,
        member_select_menu: componentUIs.member_select_menu,
        radio_group: {
          name: "Radio Group",
          data: {
            label: "", required: false, options: [],
          },
          UI: [
            {
              element: "input",
              name: "Label",
              storeAs: "label",
            },
            "_",
            {
              element: "input",
              name: "Description",
              storeAs: "description",
            },
            "-",
            {
              element: "menu",
              name: "Options",
              storeAs: "options",
              max: 10,
              types: {
                option: "Option",
              },
              UItypes: {
                option: {
                  name: "Option",
                  data: { label: "Option", value: "" },
                  pullVariables: true,
                  height: 606,
                  UI: [
                    {
                      element: "input",
                      storeAs: "label",
                      name: "Label",
                    },
                    "_",
                    {
                      element: "input",
                      storeAs: "description",
                      name: "Description",
                    },
                    "_",
                    {
                      element: "toggle",
                      name: "Toggled On By Default?",
                      storeAs: "default"
                    },
                    "_",
                    {
                      element: "input",
                      storeAs: "value",
                      name: "Value"
                    },
                  ],
                }
              }
            },
            "-",
            {
              element: "store",
              name: "Store The Selected Option Value As",
              storeAs: "store"
            }

          ]
        },
        checkbox_group: {
          name: "Checkbox Group",
          data: {},
          UI: [

            {
              element: "input",
              name: "Label",
              storeAs: "label",
            },
            "_",
            {
              element: "input",
              name: "Description",
              storeAs: "description",
            },
            "-",
            {
              element: "menu",
              name: "Options",
              storeAs: "options",
              max: 10,
              types: {
                option: "Option",
              },
              UItypes: {
                option: {
                  name: "Checkbox",
                  data: { label: "Checkbox", value: "" },
                  pullVariables: true,
                  UI: [
                    {
                      element: "input",
                      storeAs: "label",
                      name: "Label",
                    },
                    "_",
                    {
                      element: "input",
                      storeAs: "description",
                      name: "Description",
                    },
                    "_",
                    {
                      element: "input",
                      storeAs: "value",
                      name: "Push To Selection List As",
                    },
                    "_",
                    {
                      element: "toggle",
                      name: "Toggled On By Default?",
                      storeAs: "default"
                    },
                    "-",
                    {
                      element: "store",
                      storeAs: "store",
                      name: "Store State As"
                    },
                  ],
                }
              }
            },
            "_",
            {
              element: "store",
              name: "Store Selection List As",
              storeAs: "store"
            }
          ]
        },
        checkbox: {
          name: "Checkbox",
          data: {},
          UI: [
            {
              element: "input",
              storeAs: "label",
              name: "Label",
            },
            "_",
            {
              element: "input",
              storeAs: "description",
              name: "Description",
            },
            "_",
            {
              element: "toggle",
              name: "Toggled On By Default?",
              storeAs: "default"
            },
            "-",
            {
              element: "store",
              storeAs: "store",
              name: "Store State As"
            },
          ]
        },
        upload: {
          name: "File Upload",
          data: {},
          UI: [
            {
              element: "input",
              storeAs: "label",
              name: "Label",
            },
            "_",
            {
              element: "input",
              storeAs: "description",
              name: "Description",
            },
            "-",
            {
              element: "inputGroup",
              nameSchemes: ["Min Files", "Max Files"],
              storeAs: ["min", "max"]
            },
            "_",
            {
              element: "toggle",
              name: "Required",
              storeAs: "required"
            },
            "-",
            {
              element: "store",
              storeAs: "store",
              name: "Store Attachments As"
            },
          ]
        }
      },
    },
    "-",
    {
      name: "Once Submit, Run",
      element: "actions",
      storeAs: "actions",
    },
    "_",
    {
      element: "store",
      storeAs: "store",
      name: "Store Interaction As",
    },
    "_",
    {
      element: "store",
      storeAs: "storeAuthorAs",
      name: "Store User As",
    },
  ],

  compatibility: ["Any"],
  subtitle: (values, constants) => {
    return `${values.title} - ${values.modalComponents.length} Components`
  },

  async run(values, message, client, bridge) {
    var inter

    let links = {}

    let components = []

    for (let componentIndex in values.modalComponents) {
      let component = values.modalComponents[componentIndex].data
      links[componentIndex] = { store: component.store }
      if (values.modalComponents[componentIndex].type == "input") {
        let componentData = {
          type: 18,
          label: bridge.transf(component.label),
          description: component.description ? bridge.transf(component.description) : null,
          component: {
            placeholder: bridge.transf(component.placeholder),
            minLength: `${component.min}`.trim() != "" ? parseFloat(bridge.transf(component.min)) : 0,
            maxLength: `${component.max}`.trim() != "" ? parseFloat(bridge.transf(component.max)) : 4000,
            value: component.value ? bridge.transf(component.value) : null,
            required: component.required,
            style: component.style == "Input" ? 1 : 2,
            customID: componentIndex,
            type: 4,
          },
        }
        components.push(componentData)
      } else if (values.modalComponents[componentIndex].type == "select_menu") {
        links[componentIndex] = { store: component.storeSelectionAs, options: {} }
        let options = component.options.map((option, optionIndex) => {
          let emoji
          if (option?.data?.emojiName) {
            emoji = {
              name: bridge.transf(option.data.emojiName),
            }
            if (option.data.emojiID) {
              emoji.id = bridge.transf(option.data.emojiID)
            }
          }
          links[componentIndex].options[optionIndex] = { value: option.data.value, actions: option.data.actions }
          return {
            label: bridge.transf(option.data.label),
            value: optionIndex,
            description: option.data.description ? bridge.transf(option.data.description) : null,
            default: option.data.default || false,
            emoji,
          }
        })

        let componentData = {
          type: 18,
          label: bridge.transf(component.label),
          description: component.description ? bridge.transf(component.description) : null,
          component: {
            type: 3, // String Select
            customID: componentIndex,
            placeholder: bridge.transf(component.placeholder),
            minValues: parseInt(component.min) || 1,
            maxValues: parseInt(component.max) || 1,
            options,
            required: component.required || false,
            disabled: component.disabled || false,
          },
        }
        components.push(componentData)
      } else if (
        values.modalComponents[componentIndex].type == "role_select_menu" ||
        values.modalComponents[componentIndex].type == "channel_select_menu" ||
        values.modalComponents[componentIndex].type == "member_select_menu"
      ) {
        links[componentIndex] = { store: component.storeSelectionAs, options: {} }
        let typeMap = {
          role_select_menu: 6,
          channel_select_menu: 8,
          member_select_menu: 5,
        }
        let componentData = {
          type: 18,
          label: bridge.transf(component.label),
          description: component.description ? bridge.transf(component.description) : null,
          component: {
            type: typeMap[values.modalComponents[componentIndex].type],
            customID: componentIndex,
            placeholder: bridge.transf(component.placeholder),
            minValues: parseInt(component.min) || 1,
            maxValues: parseInt(component.max) || 1,
            required: component.required || false,
            disabled: component.disabled || false,
          },
        }
        components.push(componentData)
      } else if (values.modalComponents[componentIndex].type == "text_display") {
        let componentData = {
          type: ComponentTypes.TEXT_DISPLAY,
          content: bridge.transf(component.text),
        }
        components.push(componentData)
      } else if (values.modalComponents[componentIndex].type == "radio_group") {
        links[componentIndex] = { store: component.store }
        let componentData = {
          type: 18,
          label: bridge.transf(component.label),
          description: component.description ? bridge.transf(component.description) : null,
          component: {
            type: 21,
            customID: componentIndex,
            custom_id: componentIndex,
            options: component.options.map((option, optionIndex) => {
              return {
                label: bridge.transf(option.data.label),
                value: bridge.transf(option.data.value),
                description: bridge.transf(option.data.description),
                default: option.data.default
              }
            })
          }
        }
        components.push(componentData);
      } else if (values.modalComponents[componentIndex].type == "checkbox_group") {
        links[componentIndex] = { store: component.store }
        let componentData = {
          type: 18,
          label: bridge.transf(component.label),
          description: component.description ? bridge.transf(component.description) : null,
          component: {
            type: 22,
            customID: componentIndex,
            custom_id: componentIndex,
            options: component.options.map((option, optionIndex) => {
              links[`${componentIndex}_${option.data.value}`] = { store: option.data.store, value: option.data.value };
              return {
                label: bridge.transf(option.data.label),
                value: bridge.transf(option.data.value),
                description: bridge.transf(option.data.description),
                default: option.data.default
              }
            })
          }
        };
        components.push(componentData);
      } else if (values.modalComponents[componentIndex].type == "checkbox") {
        links[componentIndex] = { store: component.store }
        let componentData = {
          type: 18,
          label: bridge.transf(component.label),
          description: component.description ? bridge.transf(component.description) : null,
          component: {
            type: 23,
            custom_id: componentIndex,
            customID: componentIndex,
            default: component.default
          }
        }
        components.push(componentData);
      } else if (values.modalComponents[componentIndex].type == "upload") {
        let componentData = {
          type: 18,
          label: bridge.transf(component.label),
          description: component.description ? bridge.transf(component.description) : null,
          component: {
            type: 19,
            customID: componentIndex,
            custom_id: componentIndex,
            required: component.required,
            max_values: component.max,
            min_values: component.min,
            maxValues: component.max,
            minValues: component.min
          }
        }
        components.push(componentData);
      }
    }

    let replyInteraction = bridge.getTemporary({ class: "interactionStuff", name: "current" })
    if (values.replyToInteraction && replyInteraction?.getOriginal) {
      inter = replyInteraction
    } else {
      inter = await bridge.getInteraction(values.interaction)
    }

    var modal = {
      title: bridge.transf(values.title),
      customID: inter.id,
      components,
    }

    inter.createModal(modal)

    let handleModalSubmit = async (interaction) => {
      if (interaction.type == 5 && interaction.data.customID == inter.id) {
        client.off("interactionCreate", handleModalSubmit)
        let rows = interaction.data.components.raw

        for (let row in rows) {
          let component = rows[row].component
          if (!component) continue
          let link = links[component.customID != undefined ? component.customID : component.custom_id]

          if (component.type == ComponentTypes.STRING_SELECT) {
            let selectionValues = [];
            for (let selection of component.values) {
              let option = links[component.customID].options[selection]
              selectionValues.push(option.value)
              await bridge.runner(option.actions)
            }
            bridge.store(link.store, selectionValues)
          } else if (component.type == ComponentTypes.ROLE_SELECT) {
            let finalSelection = []
            for (let roleID of component.values) {
              let role = await bridge.getRole({ value: roleID, type: "id" })
              finalSelection.push(role)
            }
            bridge.store(link.store, finalSelection)
          } else if (component.type == ComponentTypes.CHANNEL_SELECT) {
            let finalSelection = []
            for (let channelID of component.values) {
              let channel = await bridge.getChannel({ value: channelID, type: "id" })
              finalSelection.push(channel)
            }
            bridge.store(link.store, finalSelection)
          } else if (component.type == ComponentTypes.USER_SELECT) {
            let finalSelection = []
            for (let memberID of component.values) {
              let member = await bridge.getUser({ value: memberID, type: "id" })
              finalSelection.push(member)
            }
            bridge.store(link.store, finalSelection)
          } else if (component.type == 22) {
            let finalSelection = [];
            for (let optionValue in component.values) {
              let option = links[`${row}_${component.values[optionValue]}`]
              bridge.store(option.store, true);
              finalSelection.push(option.value);
            }
            bridge.store(link.store, finalSelection)
          } else if (component.type == ComponentTypes.FILE_UPLOAD) {
            let attachmentsList = [];
            for (let attachment in component.values) {
              let attachmentData = interaction.data.resolved.attachments.get(component.values[attachment]);
              attachmentsList.push(attachmentData);
            }
            bridge.store(link.store, attachmentsList)
          } else {
            bridge.store(link.store, component.value)
          }
        }

        bridge.store(values.store, interaction)
        bridge.createTemporary({ class: "interactionStuff", name: "current", value: interaction })

        bridge.runner(values.actions)
      }
    }

    client.on("interactionCreate", handleModalSubmit)

    setTimeout(() => {
      client.off("interactionCreate", handleModalSubmit)
    }, 3600000)
  },
}