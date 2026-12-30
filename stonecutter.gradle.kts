plugins {
	id("dev.kikugie.stonecutter")
}

stonecutter active "26.4.1"

// See https://stonecutter.kikugie.dev/wiki/config/params
stonecutter parameters {
	swaps["mod_version"] = "\"${property("mod.version")}\";"
	swaps["minecraft"] = "\"${node.metadata.version}\";"
	constants["release"] = property("mod.id") != "template"

	// Swap output skips the replacements below, so each branch gives the final method name.
	swaps["render_camera_overlays"] = when {
		current.parsed < "1.21" -> "method = \"render\","
		current.parsed < "26.1" -> "method = \"renderCameraOverlays\","
		else -> "method = \"extractCameraOverlays\","
	}
	swaps["render_screen_effect"] = when {
		current.parsed <= "26.1.2" -> "method = \"renderScreenEffect\","
		else -> "method = \"submit\","
	}

	replacements {
		string(current.parsed >= "1.20.5", "java17replacements") {
			replace(".get(0)", ".getFirst()")
		}
		string(current.parsed >= "1.21.8") {
			replace("RenderType::guiTextured", "RenderPipelines.GUI_TEXTURED")
		}
		string(current.parsed >= "1.21.11") {
			replace("ResourceLocation", "Identifier")
		}
		string(current.parsed >= "26.1") {
			replace("GuiGraphics", "GuiGraphicsExtractor")
			replace("renderCameraOverlays", "extractCameraOverlays")
			replace("renderTextureOverlay", "extractTextureOverlay")
			replace("renderVignette", "extractVignette")
			replace("renderConfusionOverlay", "extractConfusionOverlay")
			replace("renderPortalOverlay", "extractPortalOverlay")
			replace("renderSpyglassOverlay", "extractSpyglassOverlay")
			replace("render(", "extractRenderState(")
			replace("renderListSeparators", "extractListSeparators")
			replace("renderContent", "extractContent")
			replace(".drawString(", ".text(")
			replace("drawCenteredString", "centeredText")
			replace("renderTransparentBackground", "extractTransparentBackground")
			replace("renderListBackground", "extractListBackground")
			replace("renderBlurredBackground", "extractBlurredBackground")
		}
		string(current.parsed > "26.1.2") {
			replace("renderArmWithItem", "submitArmWithItem")
			replace("renderWater", "submitWater")
			replace("I18n.exists(", "Language.getInstance().has(")
			replace("Objects.requireNonNull(minecraft).setScreen(", "minecraft.gui.setScreen(")
		}

		string(current.parsed > "26.2" && current.parsed <= "26.3") {
			replace(".blaze3d.pipeline.", ".renderpearl.api.pipeline.")
			replace("/blaze3d/pipeline/", "/renderpearl/api/pipeline/")
		}
	}
}