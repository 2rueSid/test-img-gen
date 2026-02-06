# Image Generation Workflow

## Goals

Create a workflow (script) in python to be able to generate a consistent brand-style AI images. In order to achieve branding-context-continuity we would use the following mechanisms.

### Style

Style is a set of images that is passed along with the request.

For example - vintage style or black and white.

Maximum is 10 images.

### Style prompt

A pre-defined prompt that describes style used as well as the constraints and different features image can include. Shouldn't be long and correspond to the style images.

### Brand color palette

A list of hex colors that can be used to generate image. This option is optional and allows to control colors of the output images.

### Input Text prompt

The text passed by the user, this part is required and should describe what user wants to see in the image.

### What to avoid prompt

This part is optional and can be used along with the input text prompt, where user defines

## Requirements

- The output should be a python script
- there's should be only a single style defined, refer to the images in the ./imgs directory
- Style prompt doesn't need to be long and focus on constrainting the LLM, define general guidlines and explanations how to work with the provided images and description of the style.
- Style and Style prompt should be hardcoded.
- generated images should be stored in the ./output directory
- read .env file for API tokens


## Tasks

1. Read images in the ./imgs directory
   - create a style prompt that follorws provided requirements
   - create a list of hex colors your read from the ./imgs folder
   - prepare a functions to pass them into the image generation prompt; This might be a base64 ecnoded bytes
2. Create a core functionality
   - encode images to base64
   - combine images with style prompt and colors
   - create a master prompt where all pieces are conected together and you need to give the precise instructions for LLM to follow to generate the best consistent images that follow the requirements and style.
3. Create two wariations
   - First variation. Freepik. Use this API to generate image https://docs.freepik.com/api-reference/mystic/post-mystic
   - Second variation. Openrouter. Use this instructions to generate image https://openrouter.ai/docs/guides/overview/multimodal/image-generation. use Sourceful: Riverflow V2 Pro model.
   - Important to follow the documentation and links provided to grasp the possible input parameters
