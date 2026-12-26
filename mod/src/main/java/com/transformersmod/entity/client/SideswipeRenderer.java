package com.transformersmod.entity.client;

import com.transformersmod.TransformersMod;
import com.transformersmod.entity.SideswipeEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import org.jetbrains.annotations.Nullable;
import software.bernie.geckolib.model.DefaultEntityGeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

public class SideswipeRenderer extends GeoEntityRenderer<SideswipeEntity> {
    public SideswipeRenderer(EntityRendererProvider.Context context) {
        super(context, new DefaultEntityGeoModel<>(ResourceLocation.fromNamespaceAndPath(
                TransformersMod.MODID, "sideswipe")) {
            @Override public ResourceLocation getModelLocation(SideswipeEntity animatable) {
                return ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "geo/entity/sideswipe.geo.json");
            }
            @Override public ResourceLocation getTextureLocation(SideswipeEntity animatable) {
                return ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "textures/entity/sideswipe.png");
            }
            @Override public ResourceLocation getAnimationResourceLocation(SideswipeEntity animatable) {
                return ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "animations/entity/sideswipe.animation.json");
            }
        });
    }
}
