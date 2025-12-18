// @ts-check

/** @type {import('@docusaurus/plugin-content-docs').SidebarsConfig} */
const sidebars = {
  tutorialSidebar: [
    'intro',
    {
      type: 'category',
      label: 'Getting Started',
      items: ['getting-started/installation', 'getting-started/quickstart'],
    },
    {
      type: 'category',
      label: 'Course Modules',
      items: [
        'modules/ros2',
        'modules/digital-twin',
        'modules/nvidia-isaac',
        'modules/vision-language-action'
      ],
    },
    {
      type: 'category',
      label: 'AI Integration',
      items: [
        'ai/whisper',
        'ai/llm-planning',
        'ai/vla-models'
      ],
    },
    {
      type: 'category',
      label: 'Simulation',
      items: [
        'simulation/gazebo',
        'simulation/isaac-sim',
        'simulation/unity'
      ],
    },
    {
      type: 'category',
      label: 'Hardware',
      items: [
        'hardware/unitree',
        'hardware/hiwonder',
        'hardware/sensors'
      ],
    },
    'api-reference',
    'troubleshooting',
  ],
};

module.exports = sidebars;