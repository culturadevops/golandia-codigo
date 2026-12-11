
void main_manejarPrecio(net_http_ResponseWriter w,net_http_Request *r)

{
  byte bVar1;
  error err;
  dword extraout_EAX;
  net_url_Values v;
  int ~r0;
  internal_abi_ITab *extraout_RAX;
  net_url_Values v_00;
  short *extraout_RAX_00;
  internal_abi_ITab *val;
  int extraout_RAX_01;
  int in_RCX;
  internal_abi_Type *piVar2;
  internal_abi_ITab *~r0_00;
  int iVar3;
  net_url_Values in_RBX;
  int extraout_RBX;
  internal_abi_Type *extraout_RBX_00;
  internal_abi_Type *extraout_RBX_01;
  internal_abi_Type *extraout_RBX_02;
  internal_abi_Type *pos;
  dword dVar4;
  int unaff_R14;
  bool bVar5;
  undefined1 uStack0000000000000000;
  int iStack0000000000000018;
  string in_stack_ffffffffffffff88;
  string in_stack_ffffffffffffff98;
  __interface___ in_stack_ffffffffffffffa8;
  internal_abi_ITab *in_stack_ffffffffffffffc0;
  internal_abi_ITab *piVar6;
  uint8 *codigo_ptr;
  
  iStack0000000000000018 = in_RCX;
                    /* Unresolved local var: int total@[???]
                       Unresolved local var: error err@[???] */
  while (&uStack0000000000000000 <= *(undefined1 **)(unaff_R14 + 0x10)) {
    runtime_morestack_noctxt();
  }
  net_url___URL__Query(*(net_url_URL **)(iStack0000000000000018 + 0x10),in_RBX);
  net_url_Values_Get(v,in_stack_ffffffffffffff88,in_stack_ffffffffffffff98);
  strconv_Atoi(in_stack_ffffffffffffff88,~r0,(error)in_stack_ffffffffffffff98);
  if (extraout_RBX != 0) {
    net_http_Error((net_http_ResponseWriter)in_stack_ffffffffffffff88,in_stack_ffffffffffffff98,
                   (int)r);
    return;
  }
  piVar6 = extraout_RAX;
  net_url___URL__Query(*(net_url_URL **)(iStack0000000000000018 + 0x10),(net_url_Values)0x0);
  net_url_Values_Get(v_00,in_stack_ffffffffffffff88,in_stack_ffffffffffffff98);
                    /* Unresolved local var: int suma@[???]
                       Unresolved local var: int32 c@[???] */
  piVar2 = extraout_RBX_00;
  if (((extraout_RBX_00 == (internal_abi_Type *)&DAT_00000008) && (*extraout_RAX_00 == 0x4f47)) &&
     ((char)extraout_RAX_00[1] == 'L')) {
    pos = (internal_abi_Type *)0x0;
    iVar3 = 0;
    while ((int)pos < 5) {
      bVar1 = *(byte *)((int)extraout_RAX_00 + (int)((int)&pos->Size_ + 3));
      dVar4 = (dword)bVar1;
      if (bVar1 < 0x80) {
        pos = (internal_abi_Type *)((int)&pos->Size_ + 1);
      }
      else {
        runtime_decoderune(in_stack_ffffffffffffff88,(int)extraout_RAX_00 + 3,5,(uint)pos);
        piVar2 = extraout_RBX_01;
        pos = extraout_RBX_01;
        dVar4 = extraout_EAX;
      }
      if (9 < (dword)(dVar4 - 0x30)) {
        bVar5 = false;
        goto LAB_00628e30;
      }
      iVar3 = iVar3 + (sdword)(dVar4 - 0x30);
    }
    bVar5 = iVar3 == 0x11;
  }
  else {
    bVar5 = false;
  }
LAB_00628e30:
  if (bVar5) {
    piVar2 = (internal_abi_Type *)((int)piVar6 * 0x55);
    val = (internal_abi_ITab *)
          (((int)((int)&piVar2->Size_ +
                 SUB168(SEXT816(-0x5c28f5c28f5c28f5) * SEXT816((int)piVar2),8)) >> 6) -
          ((int)piVar2 >> 0x3f));
  }
  else {
    val = piVar6;
  }
  iVar3 = 0;
  if (r != (net_http_Request *)0x0) {
    piVar2 = (internal_abi_Type *)(r->Method).len;
    ~r0_00 = (internal_abi_ITab *)(uint)*(dword *)&r->URL;
    do {
      iVar3 = ((uint)~r0_00 & *(uint *)main__typeAssert_0) * 0x10;
      if (*(internal_abi_Type **)(main__typeAssert_0 + iVar3 + 8) == piVar2) {
        iVar3 = *(int *)(main__typeAssert_0 + iVar3 + 0x10);
        goto LAB_00628e87;
      }
      ~r0_00 = (internal_abi_ITab *)((int)&~r0_00->Inter + 1);
    } while (*(internal_abi_Type **)(main__typeAssert_0 + iVar3 + 8) != (internal_abi_Type *)0x0);
    runtime_typeAssert((internal_abi_TypeAssert *)&main__typeAssert_0,piVar2,~r0_00);
    iVar3 = extraout_RAX_01;
    piVar2 = extraout_RBX_02;
    in_stack_ffffffffffffffc0 = val;
  }
LAB_00628e87:
  runtime_convT64((uint64)val,piVar2);
  err.data = piVar6;
  err.tab = in_stack_ffffffffffffffc0;
  fmt_Fprintf((io_Writer)in_stack_ffffffffffffff88,in_stack_ffffffffffffff98,
              in_stack_ffffffffffffffa8,iVar3,err);
  return;
}


