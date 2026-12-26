package com.transformersmod.entity.client;

import com.transformersmod.projectile.IonBoltEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.ThrownItemRenderer;

/** Renderer do Tiro de Íon (usa o item padrão do projétil: fragmento de Energon). */
public class IonBoltRenderer extends ThrownItemRenderer<IonBoltEntity> {
    public IonBoltRenderer(EntityRendererProvider.Context context) {
        super(context);  // construtor (Context) da 1.21.x; (Context,float) não existe
    }
}
